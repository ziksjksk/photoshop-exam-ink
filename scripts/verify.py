"""Decode every frame and cross-check the delivery bundle."""
import argparse
import json
from pathlib import Path
import av
from PIL import Image
from psd_tools import PSDImage
from pypdf import PdfReader
from timeline import plan, check


def video(path, expected=None):
    with av.open(str(path)) as f:
        stream = f.streams.video[0]
        check(stream.codec_context.name == "h264" and not f.streams.audio, "Expected silent H.264")
        last = -1
        count = 0
        rate = float(stream.average_rate)
        for frame in f.decode(stream):
            check(not frame.is_corrupt and frame.pts is not None and frame.pts > last, "Bad frame")
            check(abs(float(frame.time)-count/rate) < .51/rate, "Video timestamp gap")
            last = frame.pts
            count += 1
        check(count and (not stream.frames or count == stream.frames), "Incomplete video")
        if expected is not None:
            check(count == expected, "Frame count mismatch")
        return dict(frames=count, fps=rate, seconds=round(count/rate,3),
                    width=stream.codec_context.width, height=stream.codec_context.height)


def bundle(root):
    info = json.loads((root/"manifest.json").read_text("utf8"))
    stats = video(root/"exam.mp4", info["frames"])
    check(all(stats[k]==info[k] for k in ("width","height","fps")), "Video profile mismatch")
    pages, shots = plan(root/"replay")
    check(len(shots)==len(info["shots"]), "Shot count mismatch")
    for role in ("paper","card"):
        with (root/(role+".pdf")).open("rb") as stream:
            pdf = PdfReader(stream)
            check(len(pdf.pages)==sum(p["role"]==role for p in pages.values()), role)
    for name,p in pages.items():
        psd = PSDImage.open(root/"psd"/(name+".psd"))
        check(psd.size==p["size"] and [l.name for l in psd]==["底图"]+list(dict(p["ink"])), name)
        check((root/"replay"/name/"replay.jsx").stat().st_size > 0, name)
        with Image.open(root/"replay"/name/"sheet.png") as sheet:
            sheet.verify()
    return dict(**stats, pages=len(pages), mode=info["mode"], manual_review="required")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    root = parser.parse_args().path
    print(bundle(root) if root.is_dir() else video(root))
