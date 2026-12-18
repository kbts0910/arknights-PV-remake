"""Shot 06. Native 1920 x 1080 coordinates. Frame numbers are 0-based."""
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
# The coda and the incoming ink/footage are composited by a separate pass.
SPAN=range(2147,2416)
START,END=SPAN.start,SPAN.stop-1
REGION=(132,948)
def timing():
 rows=[];hold=[];prev=None
 for n,im in grab(range(2143,2419)):
  v=area0(im[132:948],(480,204))
  t=area0(im[:125],(80,10));b=area0(im[957:],(80,10))
  l=cv.cvtColor(v,cv.COLOR_BGR2GRAY)
  d=cv.absdiff(v,prev) if prev is not None else v*0
  prev=v
  q=np.abs(cv.Laplacian(l,cv.CV_32F))
  rows.append([n,*v.mean(axis=(0,1)),v.std(),q.mean(),d.mean(),np.mean(d>18),t.mean(),b.mean()])
  if n in SPAN and d.mean()<.9:hold.append(n)
  if n in [2147,2205,2259,2316,2395,2401,2415] or (d.mean()>16):print(n,np.round(rows[-1][1:],2),flush=True)
 print('hold candidates',hold)
 np.savetxt(str(QA/'timing.csv'),rows,delimiter=',',fmt='%.6f',header='n,b,g,r,contrast,sharp,delta,change,top,foot')
def area0(v,size):return cv.resize(v,size,interpolation=cv.INTER_AREA)
if __name__=='__main__':
 ns=[2146,2147,2148,2150,2154,2164,2180,2204,
     2205,2206,2209,2218,2230,2241,2256,2258,
     2259,2260,2264,2271,2280,2294,2309,2315,
     2316,2317,2321,2327,2340,2354,2366,2377,
     2385,2392,2396,2399,2400,2403,2410,2415]
 sheets(ns,tag='ref',w=520,r=4,c=2)
 timing()
