"""Local motion studies at the sky, the sun and the wings."""
from .plate import *
def strips():
 S=np.stack([c.resize(frame(n),(960,408),interpolation=c.INTER_AREA) for n in range(3712,3912)])
 rects=[]
 for x in [172,269,1407,1507,1577,1648,1715,1755]:
  z=S[:,:,x//2-3:x//2+3].mean(2)
  rects.append(c.resize(u8(z),(408,124)))
 save(Q/'slit.jpg',np.vstack(rects))
 sunsets=[]
 for n in (3712,3726,3746,3776,3796,3817,3839,3860,3880,3908):
  im=frame(n)[70:814,1390:1904]
  sunsets.append(resized(im,.47))
 save(Q/'panels.jpg',np.vstack([np.hstack(sunsets[:5]),np.hstack(sunsets[5:])]))
def focusbird(n,index):
 u=draw_no(n)-draw_no(3839)
 x,y,w,h=[(475+3.85*u,331-2.4*u,260,311),(311+3.1*u,196-1.65*u,208,254),(308+3.3*u,671-2.*u,210,266),(1499+.89*u,174-2.99*u,185,220)][index]
 x=round(x);y=round(y)
 a=c.getRectSubPix(frame(n),(w,h),(x,y))
 # Subtract slow gradient to locate the primary and secondary feathers.
 v=c.cvtColor(a,c.COLOR_BGR2GRAY).astype('float32')
 im=c.resize(v,None,fx=.25,fy=.25,interpolation=c.INTER_AREA)
 light=c.morphologyEx(im,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(25,25)))
 light=c.GaussianBlur(light,(0,0),1.3)
 d=c.resize(light,(w,h),interpolation=c.INTER_CUBIC)-v
 im=u8(unit((d+1.)/max(11.,np.percentile(d,92.)))*168.)
 g=c.cvtColor(im,c.COLOR_GRAY2BGR)
 c.line(g,(0,h//2),(w,h//2),(116,85,59),1)
 c.line(g,(w//2,0),(w//2,h),(116,85,59),1)
 c.putText(g,str(n),(5,20),0,.56,(113,161,232),1,c.LINE_AA)
 return g
def resized(q,s):return c.resize(q,None,fx=s,fy=s,interpolation=c.INTER_AREA)
def flight():
 for j in range(4):
  patches=[focusbird(n,j) for n in range(3764,3908,4)]
  save(Q/f'wing_{j}.jpg',np.vstack([np.hstack(patches[i:i+6]) for i in range(0,len(patches),6)]))
def details():
 for j in [0,3]:
  patches=[focusbird(n,j) for n in range(3810,3858)]
  save(Q/f'beats_{j}.jpg',np.vstack([np.hstack(patches[i:i+8]) for i in range(0,len(patches),8)]))
if __name__=='__main__':strips();flight();details()
