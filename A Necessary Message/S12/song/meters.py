"""Characterise pigment / lens deviations and local registration."""
from validate import *
import time
QUICK=[4328,4332,4343,4353,4366,4375,4376,4377,4378,4379,4385,4394,4404,4416,4417,4420,4427,4438,4443,4450,4467,4470,4483,4492,4502,4503,4510,4516,4517,4518,4519,4520]
def thresholds(d):
 return [round(v,2) for v in [np.mean(abs(d)),np.percentile(np.abs(d),90.),np.percentile(np.abs(d),99.)]]
def meter(n,u,v):
 s,t=gray(v),gray(u)
 sig=U(s)-t
 levels=[]
 for width in (1920,640,240,96,56,24,12):
  small=area(sig,(width,round(width*.5625)))
  levels.append(np.abs(small).mean())
 signs=np.mean(U(v)-u,axis=(0,1))
 x,y,z=0.,0.,0.
 try:(x,y),z=cv.phaseCorrelate(U(s),U(t))
 except cv.error:pass
 print(n,'gray',np.round(levels,2),'μ',np.round(signs,2),'align',np.round([x,y,z],2),flush=True)
 d=u8(np.abs(U(v)-u)*4.)
 b=(cv.GaussianBlur(area(U(v)-u,(160,90)),(5,5),.92))
 shape=u8(127.+4.1*up(b))
 # Reassemble exact native views for independent engineering studies.
 if n in (4328,4353,4375,4376,4377,4378,4394,4417,4427,4438,4450,4467,4470,4492,4502,4503,4516,4518,4520):
  put(QA/('calc%d.png'%n),u)
  put(QA/('check%d.png'%n),v)
 return np.hstack([block(img,label,408) for img,label in [(v,n),(d,'Abs x4'),(shape,'Delta x4')]])
def profile():
 start=time.monotonic()
 sc=scene(['draft'])
 pages=[]
 for n,v in grab(QUICK):
  q=sc.render(n)
  row=meter(n,q,v)
  pages.append(row)
  if len(pages)==4:
   dump('inspect'+str(n),np.vstack(pages));pages=[]
  print('time',round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':profile()
