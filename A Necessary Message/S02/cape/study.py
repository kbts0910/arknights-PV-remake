"""Inspect the cadence of the cloak shot; no animation asset generated here."""
from pathlib import Path
import cv2 as cv
import numpy as np
ROOT=Path(__file__).resolve().parent
D=ROOT/'study'
D.mkdir(exist_ok=True)
cv.setNumThreads(2)
def observe():
 v=cv.VideoCapture(str(ROOT.parents[1]/'A Necessary Message.mp4'))
 v.set(cv.CAP_PROP_POS_FRAMES,499)
 prev=None
 pics=[]
 marks=[]
 for n in range(499,607):
  ok,frame=v.read();assert ok
  b=frame[256:816].copy()
  L=b[:,:,1]
  df=cv.absdiff(L,prev) if prev is not None else L.copy()
  stats=np.r_[n,df.mean(),np.mean(df>15),df[:,200:1050].mean(),df[:,1050:1450].mean(),df[:,1450:].mean(),L.mean(),L.min(),np.mean(L<65),np.mean(L<130)]
  marks.append(stats)
  if df.mean()>.12 or n%4==0 and n>587:
   a=cv.resize(b,(600,175),interpolation=cv.INTER_AREA)
   q=cv.copyMakeBorder(a,0,20,0,0,borderType=0,value=(30,28,25))
   cv.putText(q,'F%03d / delta %4.2f / min %d / mean %.0f'%(n,df.mean(),L.min(),L.mean()),(6,190),0,.47,(245,238,230),1,cv.LINE_AA)
   pics.append(q)
  prev=L
 v.release()
 np.savetxt(D/'marks.csv',np.array(marks),delimiter=',',fmt='%.4f',header='frame,mean_diff,sharp_diff_pct,cape_diff,lock_diff,bg_diff,mean,minimum,dark65,dark130')
 if len(pics)%2:pics.append(pics[-1])
 for i in range(0,len(pics),12):
  im=np.vstack([np.hstack(pics[j:j+2]) for j in range(i,min(i+12,len(pics)),2)])
  cv.imwrite(str(D/('sheet%02d.jpg'%i)),im,[cv.IMWRITE_JPEG_QUALITY,96])
 print('sampled %d'%(len(pics)))
if __name__=='__main__':observe()
