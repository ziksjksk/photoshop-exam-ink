"""Dark workspace with document tabs, paper viewport and live layer list."""
import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def rect(box, width, height):
    x,y,w,h = box
    scale = min(width/w, height/h)*.94
    return np.array([scale, (width-w*scale)/2-x*scale, (height-h*scale)/2-y*scale])


def tween(a,b,t):
    return a+(b-a)*t*t*(3-2*t)


def project(image, transform, width, height):
    s,x,y = transform
    return cv2.warpAffine(image, np.float32([[s,0,x],[0,s,y]]), (width,height),
                          borderValue=(38,39,42))


class Camera:
    def __init__(self, width, height):
        self.width, self.height = width,height
        self.left, self.top = width//32,height//14
        self.w, self.h = width*82//100,height-self.top
        self.frame = np.zeros((height,width,3), np.uint8)
        self.view = self.frame[self.top:,self.left:self.left+self.w]
        font = os.getenv("EXAM_INK_FONT") or "C:/Windows/Fonts/msyh.ttc"
        self.cjk = Path(font).exists()
        size = max(11, height//60)
        self.font = ImageFont.truetype(font,size) if self.cjk else ImageFont.load_default(size=size)
        self.key = None

    def panel(self, title, layers):
        key = (title, tuple(layers))
        if key == self.key:
            return
        self.key = key
        im = Image.new("RGB",(self.width,self.height),"#303134")
        d = ImageDraw.Draw(im)
        h = self.top
        d.rectangle((0,0,self.width,h),fill="#202124")
        def label(x,y,text):
            d.text((x,y),text,font=self.font,fill="#e0e3ea",anchor="lm")
        label(self.left,h*.5,"EXAM INK    /    "+title)
        r = self.left+self.w
        label(r+12,h*.5,"LAYERS")
        for i,n in enumerate(reversed(layers)):
            y = h+i*h*.7
            if i==0:
                d.rectangle((r,y,self.width,y+h*.7),fill="#525866")
            label(r+12,y+h*.35,n[:10] if self.cjk else "Layer "+str(len(layers)-i))
        for i,c in enumerate(["+","T","/","O"]):
            label(self.left*.34,h*(1.5+i*.75),c)
        d.rectangle((self.left*.23,h*5,self.left*.76,h*5+self.left*.53),fill="#143973",outline="white")
        self.frame[:] = np.asarray(im)
