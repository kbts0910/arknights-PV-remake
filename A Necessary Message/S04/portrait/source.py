"""Shot 04. Native 1920 x 1080 coordinates. Frame numbers are 0-based."""
from pathlib import Path
import cv2 as cv,numpy as np
cv.setNumThreads(2)
D=Path(__file__).resolve().parent
PROJECT=D.parents[1]
SOURCE=PROJECT/'A Necessary Message.mp4'
QA=D/'review';ART=D/'art'
for p in (QA,ART):p.mkdir(parents=True,exist_ok=True)
U=np.float32
W=1920;H=1080
SIZE=(W,H)
def grab(keys):
 cap=cv.VideoCapture(str(SOURCE));assert cap.isOpened(),str(SOURCE)
 keys=set(int(n) for n in keys);a,b=min(keys),max(keys)
 cap.set(cv.CAP_PROP_POS_FRAMES,a)
 for n in range(a,b+1):
  assert cap.grab()
  if n in keys:yield n,cap.retrieve()[1]
 cap.release()
def frame(n):return next(grab([n]))[1]
def dump(name,a,q=95):
 assert cv.imwrite(str(QA/(name+'.jpg')),a,[cv.IMWRITE_JPEG_QUALITY,q])
def block(im,n,w=532):
 u=cv.resize(im,(w,round(w*im.shape[0]/im.shape[1])),interpolation=cv.INTER_AREA)
 u=cv.copyMakeBorder(u,0,24,0,0,cv.BORDER_CONSTANT,value=(10,10,12))
 cv.putText(u,str(n),(8,u.shape[0]-6),0,.55,(157,223,249),1,cv.LINE_AA)
 return u
def sheets(times,tag='ref',w=520,r=4,c=2):
 carry=[]
 for n,im in grab(times):
  carry.append(block(im,n,w))
  if len(carry)>=c*r or n==max(times):
   while len(carry)%c:carry.append(np.zeros_like(carry[0]))
   dump(tag+'%04d'%n,np.vstack([np.hstack(carry[j:j+c]) for j in range(0,len(carry),c)]))
   carry=[]
def timing():
 prev=None
 data=[]
 for n,img in grab(range(1318,1508)):
  blur=cv.resize(img,(480,270),interpolation=cv.INTER_AREA)
  y=cv.cvtColor(blur,cv.COLOR_BGR2GRAY)
  if prev is None:prev=blur
  dif=cv.absdiff(blur,prev);prev=blur
  k=cv.Laplacian(y,cv.CV_32F)
  data.append([n,*np.mean(blur,axis=(0,1)),y.std(),np.abs(k).mean(),dif.mean(),(dif>20).mean(),dif[44:207,93:340].mean(),y[:30].mean(),y[-30:].mean()])
 np.savetxt(str(QA/'timing.csv'),data,fmt='%.5f',delimiter=',',header='n,b,g,r,contrast,sharp,delta,share,main,top,bottom')
if __name__=='__main__':
 sheets([1325,1327,1328,1331,1334,1337,1340,1344,1348,1352,1356,1362,1368,1375,1380,1386,1392,1398,1405,1412,1418,1425,1432,1438,1444,1450,1456,1462,1468,1474,1476,1477,1486,1499,1515,1534,1555,1573,1580,1590])
 timing()
