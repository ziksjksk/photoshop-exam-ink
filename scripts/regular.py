"""Offline Kai-style centreline paths and per-question guardrails."""
import functools,math,os
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from skimage.morphology import skeletonize
def ink_font():
 return ImageFont.truetype(os.getenv('EXAM_INK_FONT') or os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts','simkai.ttf'),128)
@functools.lru_cache(1500)
def glyph(ch):
 font=ink_font()
 a=Image.new('L',(168,168));ImageDraw.Draw(a).text((12,4),ch,font=font,fill=255)
 if not a.getbbox():raise ValueError('missing glyph '+ch)
 m=np.asarray(a.crop(a.getbbox()))>110
 pts=set(zip(*np.where(skeletonize(m))))
 edge={}
 for y,x in pts:
  edge[y,x]={(y+i,x+j) for i in (-1,0,1) for j in (-1,0,1) if (i or j) and (y+i,x+j) in pts and not (i*j and ((y+i,x) in pts or (y,x+j) in pts))}
 paths=[]
 while edge:
  p=min(edge,key=lambda p:(len(edge[p])!=1,p[0]+p[1]*.44,p))
  seq=[p]
  while edge.get(p):
   def cost(q):
    if len(seq)<2:return (q[0]-p[0])*.5-(q[1]-p[1])
    a,b=p[0]-seq[-6 if len(seq)>5 else 0][0],p[1]-seq[-6 if len(seq)>5 else 0][1]
    c,d=q[0]-p[0],q[1]-p[1]
    return -(a*c+b*d)/max(.01,math.hypot(a,b)*math.hypot(c,d))
   q=min(edge[p],key=lambda q:(cost(q),q))
   edge[p].remove(q);edge[q].remove(p)
   if not edge[p]:del edge[p]
   seq.append(q);p=q
  edge.pop(p,None)
  if len(seq)<4:continue
  arr=cv2.approxPolyDP(np.float32(seq)[:,::-1].copy(),1.5,False).reshape(-1,2)
  if len(arr)<2:continue
  if arr[0,1]>arr[-1,1]+8 or (abs(arr[0,1]-arr[-1,1])<=8 and arr[0,0]>arr[-1,0]):arr=arr[::-1]
  paths.append((arr-np.array(m.shape[::-1])/2)/110+.5)
 if not paths:raise ValueError(ch)
 return paths
def hanzi(ch,x,y,h,stroke):
 for a in glyph(ch):stroke(*(a*h+[x,y]))
def guard(paths,rect,question,margin=2):
 x,y,X,Y=rect
 for _,p in paths:
  if any(not (x+margin<=u<=X-margin and y+margin<=v<=Y-margin) for u,v in p):
   raise ValueError(f'{question}: ink outside its assigned area {rect}')


