"""Shot 09. Native 1920 x 1080 coordinates. Frame numbers are 0-based."""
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
# Full frame including the black surround.
SPAN=range(3283,3400)
START,END=SPAN.start,SPAN.stop-1
REGION=(132,948)
def timing():
 rows=[];hold=[];prev=None
 for n,im in grab(range(3278,3405)):
  v=area0(im[132:948],(480,204))
  t=area0(im[:125],(80,10));b=area0(im[957:],(80,10))
  l=cv.cvtColor(v,cv.COLOR_BGR2GRAY)
  d=cv.absdiff(v,prev) if prev is not None else v*0
  prev=v
  q=np.abs(cv.Laplacian(l,cv.CV_32F))
  rows.append([n,*v.mean(axis=(0,1)),v.std(),q.mean(),d.mean(),np.mean(d>18),t.mean(),b.mean()])
  if n in SPAN and d.mean()<.9:hold.append(n)
  if n in [3282,3283,3300,3310,3340,3358,3372,3399,3400] or (d.mean()>16):print(n,np.round(rows[-1][1:],2),flush=True)
 print('hold candidates',hold)
 np.savetxt(str(QA/'timing.csv'),rows,delimiter=',',fmt='%.6f',header='n,b,g,r,contrast,sharp,delta,change,top,foot')
def area0(v,size):return cv.resize(v,size,interpolation=cv.INTER_AREA)
if __name__=='__main__':
 ns=[3278,3280,3281,3282,3283,3284,3285,3286,
     3287,3288,3289,3290,3292,3295,3298,3301,
     3304,3306,3308,3309,3310,3311,3313,3319,
     3323,3326,3330,3334,3338,3342,3346,3350,
     3354,3356,3358,3361,3364,3367,3369,3371,
     3372,3375,3377,3380,3384,3387,3390,3394,
     3395,3396,3397,3398,3399,3400,3401,3402]
 sheets(ns,tag='ref',w=515,r=4,c=2)
 timing()
