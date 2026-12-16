"""Hand-traced pen paths, local practice sheets only. Coordinates in pixels."""
import json,sys
from pathlib import Path
import numpy as np
NAME='GPT-6.3 Astra'
COLOR='143973'
def smooth(pts,amount=.19):
 a=np.array(pts,float)
 if len(a)>2:
  for _ in range(2):
   a=np.vstack([a[0],np.stack([a[:-1]*(1-amount)+a[1:]*amount,a[:-1]*amount+a[1:]*(1-amount)],1).reshape(-1,2),a[-1]])
 return a
def signature(x,y,width,height):
 paths=[
 [(116,72),(87,58),(43,87),(40,111),(51,143),(90,157),(107,154),(116,101),(57,115)],
 [(160,59),(141,161)],[(147,56),(190,57),(205,74),(202,95),(187,107),(154,105)],
 [(241,72),(317,60)],[(289,65),(268,168)],[(344,121),(397,118)],
 [(498,59),(456,73),(428,99),(428,119),(468,163),(486,164),(500,115),(491,99),(470,94),(454,106),(432,139)],
 [(533,156),(533,166)],[(572,81),(593,67),(629,66),(619,84),(591,111),(619,113),(628,155),(616,164),(574,166),(562,145)],
 [(719,162),(751,92),(770,62),(789,131),(797,161)],[(733,116),(790,117)],
 [(885,101),(841,104),(829,120),(842,138),(870,148),(873,167),(862,174),(843,171),(825,158)],
 [(938,63),(916,135),(916,158),(931,169),(949,156)],[(899,111),(960,104)],
 [(988,98),(971,168)],[(978,136),(1017,96),(1031,95)],
 [(1109,100),(1074,99),(1050,111),(1056,152),(1066,166),(1084,164),(1104,116),(1102,162)]]
 return [['姓名',np.round((smooth(p)-[40,56])*[width/1070,height/117]+[x,y],2).tolist()] for p in paths]
def profile(root,scale,box=None):
 root=Path(root)
 p=root/'ink.json'
 data=json.loads(p.read_text(encoding='utf8')) if p.exists() else []
 if box:
  data=signature(*box)+[s for s in data if s[0]!='姓名']
 p.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
 (root/'pen.json').write_text(json.dumps(dict(color=COLOR,diameter=round(1.33*scale,2))),encoding='utf8')
if __name__=='__main__':
 if len(sys.argv) not in (3,7):raise SystemExit('astra.py folder scale [x y width height]')
 profile(sys.argv[1],float(sys.argv[2]),list(map(float,sys.argv[3:])))

