"""Song. Native 1920 x 1080 coordinates. Frame numbers are 0-based."""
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
SPAN=range(4328,4521)
START,END=SPAN.start,SPAN.stop-1
REGION=(0,1080)
def timing():
 rows=[];hold=[];prev=None
 for n,im in grab(range(4322,4524)):
  v=area0(im,(480,270))
  t=area0(im[:125],(80,10));b=area0(im[957:],(80,10))
  l=cv.cvtColor(v,cv.COLOR_BGR2GRAY)
  d=cv.absdiff(v,prev) if prev is not None else v*0
  prev=v
  q=np.abs(cv.Laplacian(l,cv.CV_32F))
  rows.append([n,*v.mean(axis=(0,1)),v.std(),q.mean(),d.mean(),np.mean(d>18),t.mean(),b.mean()])
  if n in SPAN and d.mean()<1.4:hold.append(n)
  if n in [4326,4327,4328,4330,4345,4360,4372,4378,4390,4418,4425,4440,4457,4471,4492,4508,4518,4520,4521] or (d.mean()>16):print(n,np.round(rows[-1][1:],2),flush=True)
 print('hold candidates',hold)
 np.savetxt(str(QA/'timing.csv'),rows,delimiter=',',fmt='%.6f',header='n,b,g,r,contrast,sharp,delta,change,top,foot')
def area0(v,size):return cv.resize(v,size,interpolation=cv.INTER_AREA)
if __name__=='__main__':
 timing()
 times=[4326,4327,4328,4329,4330,4331,4332,4334,
  4336,4338,4342,4346,4350,4354,4359,4364,
  4368,4371,4373,4374,4375,4376,4377,4378,
  4380,4382,4385,4388,4392,4398,4405,4410,
  4412,4415,4417,4418,4419,4420,4422,4425,
  4428,4432,4436,4440,4444,4448,4451,4456,
  4460,4462,4464,4466,4468,4469,4470,4472,
  4475,4480,4488,4495,4502,4507,4508,4509,
  4510,4512,4514,4515,4517,4519,4520,4521]
 sheets(times,w=482)
 for n,v in grab([4326,4327,4328,4329,4332,4339,4345,4353,4365,4373,4375,4382,4392,4412,4420,4426,4432,4455,4465,4472,4495,4511,4517,4520]):dump('key%d'%n,v,97)
