"""Render a planned, multi-page handwriting session. No answer generation."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

import av
import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage
from camera import Camera, rect, tween, project
from timeline import load, plan, samples, check
from verify import bundle


class Movie:
    def __init__(self, path, w,h,fps):
        self.out = av.open(str(path),"w",options={"movflags":"+faststart"})
        self.stream = self.out.add_stream("libx264",rate=fps)
        codec = self.stream.codec_context
        codec.width,codec.height,codec.pix_fmt = w,h,"yuv420p"
        codec.options = {"preset":"veryfast","crf":"17"}
        self.count = 0

    def send(self, image, repeat=1):
        for _ in range(repeat):
            f = av.VideoFrame.from_ndarray(image,format="rgb24")
            f.pts = self.count
            for packet in self.stream.encode(f):
                self.out.mux(packet)
            self.count += 1

    def close(self):
        for packet in self.stream.encode():
            self.out.mux(packet)
        self.out.close()


def draw(img, path, rgb, diameter, transform=(1,0,0)):
    scale,x,y = transform
    pts = np.rint((np.asarray(path)*scale+[x,y])*16).astype("int32")
    cv2.polylines(img,[pts],False,rgb,max(1,round(scale*diameter)-1),cv2.LINE_AA,4)


def documents(root,pages,dpi):
    (root/"psd").mkdir()
    counts = {"card":0,"paper":0}
    for name,p in pages.items():
        base = Image.open(root/"replay"/name/"sheet.png").convert("RGB")
        psd = PSDImage.new("RGB",base.size,color=(255,255,255))
        psd.create_pixel_layer(base,name="Page").name = "底图"
        for layer in dict(p["ink"]):
            mask = np.zeros(base.size[::-1],np.uint8)
            for key,path in p["ink"]:
                if key==layer:
                    draw(mask,path,255,p["diameter"])
            ink = Image.new("RGB",base.size,p["rgb"])
            ink.putalpha(Image.fromarray(mask))
            psd.create_pixel_layer(ink, name="Ink").name = layer
        psd.save(root/"psd"/(name+".psd"))
        role = p["role"]
        Image.fromarray(p["image"]).save(root/(role+".pdf"),"PDF",quality=97,
            subsampling=0,resolution=dpi,append=bool(counts[role]))
        counts[role] += 1


def render(source,root,w=1920,h=1080,fps=30,speed=1,opening=2.3):
    check(w>=640 and h>=360 and not w%2 and not h%2 and fps>=24 and
          0<speed<=8 and 0<opening<=30, "Invalid output settings")
    pages,shots = plan(source)
    root.mkdir(parents=True,exist_ok=False)
    replay = root/"replay"
    replay.mkdir()
    shutil.copyfile(source/"exam.json",replay/"exam.json")
    for name,p in pages.items():
        folder = replay/name
        folder.mkdir()
        for file in ("sheet.png","ink.json"):
            shutil.copyfile(source/name/file,folder/file)
        (folder/"pen.json").write_text(json.dumps(dict(diameter=p["diameter"],color=p["color"])),encoding="utf8")
        subprocess.run([sys.executable,Path(__file__).with_name("build.py"),folder],check=True)
        p["image"] = np.array(Image.open(folder/"sheet.png").convert("RGB"))
        p["layers"] = ["底图"]
    cam = Camera(w,h)
    cam.panel("ANSWER SHEET",["底图"])
    cam.view[:]=38
    cards = [p for p in pages.values() if p["role"]=="card"]
    aspect = [p["size"][0]/p["size"][1] for p in cards]
    ah = min(cam.h*.88,w*.57/sum(aspect))
    x = round((cam.w-ah*sum(aspect))/2)
    y = round((cam.h-ah)/2)
    for page,ratio in zip(cards,aspect):
        width = max(1,int(ah*ratio))
        cam.view[y:y+int(ah),x:x+width] = cv2.resize(page["image"],(width,int(ah)),interpolation=cv2.INTER_AREA)
        x += width
    movie = Movie(root/"exam.mp4",w,h,fps)
    log = []
    previous = None
    try:
        movie.send(cam.frame,max(1,round(opening*fps)))
        for shot in shots:
            if previous is not None and log[-1].get("signature") and not shot.get("signature"):
                movie.send(cam.frame,max(0,round(7*fps)-movie.count))
            name = shot["page"]
            p = pages[name]
            image = p["image"]
            transform = rect(shot["box"],cam.w,cam.h)
            title = p["role"].upper()+"    /    "+name
            cam.panel(title,p["layers"])
            if previous==name and not np.allclose(old,transform):
                n = round(.48*fps)
                for i in range(1,n):
                    cam.view[:] = project(image,tween(old,transform,i/n),cam.w,cam.h)
                    movie.send(cam.frame)
            old,previous = transform,name
            cam.view[:] = project(image,transform,cam.w,cam.h)
            log.append(dict(page=name,question=shot.get("question"),frame=movie.count,
                            signature=shot.get("signature",False), start=shot["start"],end=shot["end"]))
            movie.send(cam.frame,round(shot["pause"]*fps))
            last = None
            for layer,path in p["ink"][shot["start"]:shot["end"]]:
                if last is not None:
                    jump = math.dist(last,path[0])*transform[0]*1920/w
                    pause = .34 if jump>220 else .14 if jump>65 else .038
                    movie.send(cam.frame,round(pause*fps/speed))
                if layer not in p["layers"]:
                    p["layers"].append(layer)
                    view = cam.view.copy()
                    cam.panel(title,p["layers"])
                    cam.view[:] = view
                scale,x,y = transform
                xy = np.asarray(path)*scale+[x,y]
                pad = p["diameter"]*scale+4
                x0,y0 = np.maximum(0,np.floor(xy.min(0)-pad)).astype(int)
                x1,y1 = np.ceil(xy.max(0)+pad).astype(int)
                roi = cam.view[y0:y1,x0:x1]
                before = roi.copy()
                for part in samples(path,scale*1920/w,fps,speed*(.45 if shot.get("signature") else 1)):
                    roi[:] = before
                    draw(roi,part,p["rgb"],p["diameter"],(scale,x-x0,y-y0))
                    movie.send(cam.frame)
                draw(image,path,p["rgb"],p["diameter"])
                last = path[-1]
    finally:
        movie.close()
    documents(root,pages,load(source/"exam.json").get("dpi",200))
    info = dict(mode="offline",frames=movie.count,width=w,height=h,fps=fps,shots=log)
    (root/"manifest.json").write_text(json.dumps(info,indent=2),encoding="utf8")
    result = bundle(root)
    (root/"verification.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path,nargs="?",help="Exam input directory; omit for --demo")
    parser.add_argument("--demo",action="store_true",help="Use the bundled original two-question fixture")
    parser.add_argument("output",type=Path)
    for key,default in (("width",1920),("height",1080),("fps",30),("speed",1.),("opening",2.3)):
        parser.add_argument("--"+key,type=type(default),default=default)
    args = parser.parse_args()
    if args.demo:
        if args.source is not None:
            parser.error("Use --demo with only the output path")
        from exam_demo import example
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as temp:
            sample=Path(temp)/"sample"
            example(sample)
            render(sample,args.output,args.width,args.height,args.fps,args.speed,args.opening)
    elif args.source is None:
        parser.error("Provide a source folder or use --demo")
    else:
        render(args.source,args.output,args.width,args.height,args.fps,args.speed,args.opening)
