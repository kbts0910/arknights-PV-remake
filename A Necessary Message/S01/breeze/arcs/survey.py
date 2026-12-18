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
FRAMES=range(316,352)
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
 v=cv.VideoCapture(str(S01/'Snowfield_01.mp4'))
 assert v.isOpened()
 v.set(cv.CAP_PROP_POS_FRAMES,min(ids))
 k=min(ids)
 for n,img in grab(ids):
  while k<n:assert v.grab();k+=1
  ret,base=v.read();assert ret;k+=1
  yield n,img,base[256:816].copy()
 v.release()
def gray(src):return cv.cvtColor(src,cv.COLOR_BGR2GRAY)
def contact():
 carry=[];stats=[];v0=None
 for n,v,base in pair(FRAMES):
  z=gray(v);p=gray(base)
  delta=U(p)-U(z)
  err=u8(126.+np.clip(delta,-49.,49.)*2.5)
  e=cv.cvtColor(err,cv.COLOR_GRAY2BGR)
  if v0 is None:step=0.
  else:step=cv.absdiff(z,v0).mean()
  v0=z
  val=[n,step,np.mean(abs(delta)),np.mean(abs(delta[160:310,100:520])),np.mean(abs(delta[290:,744:1430])),np.mean(abs(delta[:300,920:1420]))]
  print(n,np.round(val[1:],2),flush=True)
  stats.append(val)
  carry.append(np.hstack([block(a,n,w=500) for a in [v,base,e]]))
  if len(carry)==6:
   jpeg('exposure'+str(n),np.vstack(carry));carry=[]
 np.savetxt(str(QA/'survey.csv'),stats,delimiter=',',header='F,change,whole,tree,low,high',fmt='%.6f')
if __name__=='__main__':contact()
