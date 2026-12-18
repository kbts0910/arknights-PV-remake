"""The Will to Survive. Native 1920 x 1080 coordinates. Frame numbers are 0-based."""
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
SPAN=range(3549,3668)
START,END=SPAN.start,SPAN.stop-1
REGION=(132,948)
def timing():
 rows=[];hold=[];prev=None
 for n,im in grab(range(3545,3671)):
  v=area0(im[132:948],(480,204))
  t=area0(im[:125],(80,10));b=area0(im[957:],(80,10))
  l=cv.cvtColor(v,cv.COLOR_BGR2GRAY)
  d=cv.absdiff(v,prev) if prev is not None else v*0
  prev=v
  q=np.abs(cv.Laplacian(l,cv.CV_32F))
  rows.append([n,*v.mean(axis=(0,1)),v.std(),q.mean(),d.mean(),np.mean(d>18),t.mean(),b.mean()])
  if n in SPAN and d.mean()<.9:hold.append(n)
  if n in [3548,3549,3560,3586,3587,3588,3602,3610,3622,3640,3648,3656,3667,3668] or (d.mean()>16):print(n,np.round(rows[-1][1:],2),flush=True)
 print('hold candidates',hold)
 np.savetxt(str(QA/'timing.csv'),rows,delimiter=',',fmt='%.6f',header='n,b,g,r,contrast,sharp,delta,change,top,foot')
def area0(v,size):return cv.resize(v,size,interpolation=cv.INTER_AREA)
if __name__=='__main__':
 timing()
 sheets([3548,3549,3550,3552,3554,3556,3558,3560,
    3562,3564,3566,3569,3572,3575,3579,3581,
    3583,3585,3586,3587,3588,3589,3590,3592,
    3594,3598,3602,3606,3610,3614,3618,3622,
    3625,3628,3631,3634,3637,3640,3643,3646,
    3648,3651,3654,3657,3660,3663,3666,3668])
 for n,v in grab([3549,3556,3562,3573,3582,3585,3587,3588,3591,3599,3606,3618,3634,3642,3650,3656]):
  dump('key'+str(n),v)
