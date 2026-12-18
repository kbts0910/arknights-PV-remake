"""Load original local paint and project through the common F2360 coordinates."""
from art import *
from select_art import nearest
def raw(k):
 return load(k+'_raw.png'),load(k+'_count.png',0)
def retina(v,gain=.31):
 f=v.astype(U)
 return u8(f+gain*np.clip(f-blur(f,1.42),-34.,34.))
def linked(src,k,a=None,count=None,rect=None):
 if a is None:a=load(src+'_clean.png')
 if count is None:count=load(src+'_count.png',0)
 l,t,r,b=rect if rect else bounds(k)
 m=chain(move(-l,-t),transfer(src,k),move(*origin(src)))
 wh=(r-l,b-t)
 s=parts(m)[0]
 pigment=blur(a,max(0.,.435/s-.35))
 picture=warp(pigment,m,wh,interp=cv.INTER_CUBIC)
 evidence=warp(count,m,wh)
 return picture,evidence
def mix(a,b,t):
 q=t.astype(U)[:,:,None] if t.ndim==2 else t.astype(U)
 return u8(U(a)+(U(b)-a)*q)
def bridge(a,missing,radius=4,limit=22.):
 if not missing.any():return a
 hole=missing.astype('uint8')
 distance=cv.distanceTransform(hole,cv.DIST_L2,5)
 small=(distance>0)&(distance<limit)
 anchor=nearest(a,missing)
 if not small.any():return anchor
 # On very large missing areas, continue the low frequencies before filling narrow pinholes.
 if np.max(distance)>limit:
  smooth=up(blur(area(anchor,(max(2,a.shape[1]//12),max(2,a.shape[0]//12))),1.14),(a.shape[1],a.shape[0]))
  far=distance>=limit
  anchor[far]=smooth[far]
 return cv.inpaint(anchor,np.uint8(small),radius,cv.INPAINT_NS)
def grid(k,picture,rect,out,step=100,w=1030):
 r=region(k,*rect);a=picture[r].copy()
 l,t,r,b=rect
 ox=round(w*step/(r-l))
 h=round(w*(b-t)/(r-l))
 q=cv.resize(a,(w,h),interpolation=cv.INTER_AREA)
 axes=q.copy();color=(32,113,180)
 for j in range(t,b,step):
  y=round((j-t)*h/(b-t));cv.line(axes,(0,y),(w,y),color,1)
 for i in range(l,r,step):
  x=round((i-l)*w/(r-l));cv.line(axes,(x,0),(x,h),color,1)
 q=cv.addWeighted(q,.66,axes,.34,0.)
 for i in range(l,r,step):
  x=round((i-l)*w/(r-l))
  for y in [18,h-5]:
   cv.putText(q,str(i),(x+3,y),0,.42,(255,255,255),2,cv.LINE_AA)
   cv.putText(q,str(i),(x+3,y),0,.42,(8,15,26),1,cv.LINE_AA)
 for j in range(t,b,step):
  y=round((j-t)*h/(b-t))
  for x in [5,w-41]:
   cv.putText(q,str(j),(x,y+5),0,.42,(255,255,255),2,cv.LINE_AA)
   cv.putText(q,str(j),(x,y+5),0,.42,(8,15,26),1,cv.LINE_AA)
 dump(out,q)
def publish(k,a):
 put(QA/(k+'_clean.png'),a)
 dump(k+'_colours',area(a,tuple(v//2 for v in extent(k))))
def check():
 for k in SHOTS:
  a=load(k+'_clean.png')
  rect={'Hilt':(0,-100,2800,1000),'Silk':(-500,100,2400,1000),'Sight':(-300,100,2000,1000),'Song':(-100,100,2000,1000)}[k]
  grid(k,a,rect,k+'_grid',100,1430)
if __name__=='__main__':check()
