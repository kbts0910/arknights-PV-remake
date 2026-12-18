"""Locate the bristle exposures in the opening shot."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent
S01=D.parents[1];BASE=S01.parent
sys.path.insert(0,str(BASE))
from Studio.layers import Stack,draw
from Studio.source import grab,u8,unit
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
QA=D/'review'
QA.mkdir(exist_ok=True)
FRAMES=range(56,217)
PLANE=(1920,560)
U=np.float32
def jpeg(tag,img):
 assert cv.imwrite(str(QA/(tag+'.jpg')),img,[cv.IMWRITE_JPEG_QUALITY,95])
def block(im,n,w=631):
 h=round(im.shape[0]*w/im.shape[1])
 small=cv.resize(im,(w,h),interpolation=cv.INTER_AREA)
 small=cv.copyMakeBorder(small,0,18,0,0,cv.BORDER_CONSTANT,value=(31,32,32))
 cv.putText(small,str(n),(4,h+14),0,.45,(133,217,245),1,cv.LINE_AA)
 return small
def pair(ids):
 v=cv.VideoCapture(str(S01/'v8'/'Snowfield_01.mp4'))
 assert v.isOpened()
 v.set(cv.CAP_PROP_POS_FRAMES,min(ids))
 k=min(ids)
 for n,img in grab(ids):
  while k<n:assert v.grab();k+=1
  ret,base=v.read();assert ret;k+=1
  yield n,img,base[256:816].copy()
 v.release()
def gray(src):return cv.cvtColor(src,cv.COLOR_BGR2GRAY)

ORIGINAL=sorted(json.loads((S01/'v8/full.json').read_text(encoding='utf8'))['layers'],key=lambda l:l['z'])
ORIGINAL=[l for l in ORIGINAL if l['keys'][0][0]<=216 and l['keys'][-1][0]>=56]
DUR={l['keys'][0][0]:min(l['keys'][-1][0],216) for l in ORIGINAL if l['name'].startswith('A01_Wet_')}
POSES=sorted(DUR)
def contact():
 rows=[]
 for n,v,q in pair(POSES):
  def fold(x):
   return np.hstack([x[:364,:192],x[:364,1236:]])
  tile=np.hstack([block(fold(u),n,w=559) for u in [v,q]])
  rows.append(tile)
  if len(rows)==6 or n==POSES[-1]:
   jpeg('ink'+str(n),np.vstack(rows));print(n,flush=True);rows=[]
if __name__=='__main__':contact()
