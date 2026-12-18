"""Track the illuminated tips of the flourishes separately from the large type.
Motion is stored as a sparse lattice of control points in the printing block.
White and saffron pigment each have a different response to lens bloom."""
from .press import *
@lru_cache(1)
def xy():
 y,x=np.indices((H,W),'float32')
 return x,y
def intensity(n,d):
 z=spectrum(d,n>=3712)
 v=np.clip(z,0.,250.)
 dil=c.dilate(c.GaussianBlur(v,(5,5),.71),np.ones((39,39),'uint8'))
 den=c.GaussianBlur(dil,(11,11),2.46)
 return unit((z-3.)/np.maximum(65.,den-3.))
def local_gain(a):
 return c.resize(a,(W*2//3,H*2//3),interpolation=c.INTER_AREA)
def relief(a):
 b=local_gain(a)
 b=c.GaussianBlur(b,(5,5),.62)
 return u8(unit(b*1.09)*255.)
def lane(n,stamp,sample):
 l=relief(stamp);r=relief(sample)
 flow=c.calcOpticalFlowFarneback(r,l,None,.72,3,29,3,7,1.38,c.OPTFLOW_FARNEBACK_GAUSSIAN)*1.5
 # Reliable controls require enough visible type in both impressions.
 X,Y=xy()
 dx,dy=c.split(c.resize(flow,(W,H),interpolation=c.INTER_LINEAR))
 gated=c.remap(stamp,X+dx,Y+dy,c.INTER_LINEAR)
 e=c.resize(gated*sample,(W2,H2),interpolation=c.INTER_AREA)
 support=c.resize(gated*gated+sample*sample,(W2,H2),interpolation=c.INTER_AREA)
 density=c.GaussianBlur(support,(0,0),.84)
 score=2.*c.GaussianBlur(e,(0,0),.84)/np.maximum(.006,density)
 v=c.resize(flow,(W2,H2),interpolation=c.INTER_AREA)
 conf=unit((score-.18)/.49)*unit(density/.019)
 v=c.GaussianBlur(v*conf[:,:,None],(0,0),.89)/np.maximum(.21,c.GaussianBlur(conf,(0,0),.89))[:,:,None]
 mag=np.linalg.norm(v,axis=2)
 v*=np.minimum(1.,8./np.maximum(.01,mag))[:,:,None]
 if n<3690:v*=ease(n,3687,3691)
 if n>3899:v*=1.-.78*ease(n,3900,3911)
 return v
def pull(q,v,inv=False):
 u=1. if not inv else -1.
 x,y=xy();dx,dy=c.split(enlarge(v))
 return c.remap(q,x+dx*u,y+dy*u,c.INTER_CUBIC,borderMode=c.BORDER_CONSTANT)
def review(n):
 b,d=photo(n)
 f=face(prefix(n));m=intensity(n,d)
 lattice=lane(n,f,m)
 g=unit(pull(f,lattice))
 print(n,'delta',np.percentile(abs(lattice),[50,75,90,99]).round(3),'image delta',round(np.mean(abs(f-m)),4),round(np.mean(abs(g-m)),4),flush=True)
 return np.hstack([u8(a[90:303,401:795]*255.) for a in (m,f,g)])
if __name__=='__main__':
 panels=[review(n) for n in [3689,3699,3712,3748,3796,3839,3857,3876,3894,3901]]
 save(Q/'scroll.jpg',np.vstack(panels))
