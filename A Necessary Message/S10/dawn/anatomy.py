"""A small corvid in profile. Geometry is in 100ths of an orthographic unit.
Screen X is forward, screen Y down, depth Z toward the lens. Each wing has
a shoulder, an elbow, a wrist and six separated terminal flight feathers."""
import numpy as np, math
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
# x, dorsal line, ventral line, half-depth of the body
BREAST=[
 (-80.,-2.,2.,5.),(-78.,-7.,5.,11.),(-71.,-10.,8.,18.),(-53.,-6.,12.,16.),
 (-42.,-5.,15.,13.),(-32.,-7.,14.,13.),(-24.,-9.,10.,16.),(-9.,-12.,13.,21.),
 (10.,-15.,13.,19.),(25.,-16.,8.,16.),(35.,-18.,2.,13.),(45.,-17.,-4.,10.),
 (51.,-18.,-6.,10.),(57.,-21.,-7.,8.),(63.,-21.,-9.,7.),(68.,-19.,-11.,5.),
 (73.,-16.,-12.,3.),(81.,-12.,-11.6,.4)]
def loft(t,p):
 return PchipInterpolator(np.array(p)[:,0],np.array(p)[:,1:],axis=0)(t)
def bridge(width,length,closed=False,cap=False):
 f=[]
 for k in range(length-1):
  for i in range(width if closed else width-1):
   a=k*width+i;b=k*width+(i+1)%width
   f.append((a,b,b+width,a+width))
 if cap:
  f.append(tuple(range(width))[::-1]);f.append(tuple(range(width*(length-1),width*length)))
 return f
@lru_cache(1)
def shape():
 segments=12
 x=np.linspace(-80.,81.,57)
 arc=np.linspace(0,2*np.pi,segments,endpoint=False)
 upper,lower,depth=loft(x,BREAST).T
 y=(.5*(upper+lower))[:,None]+.5*(lower-upper)[:,None]*np.sin(arc)
 z=depth[:,None]*np.cos(arc)
 xyz=np.stack((np.broadcast_to(x[:,None],y.shape),y,z),axis=-1)
 return xyz.reshape(-1,3),bridge(segments,len(x),True,True)
def body(angle=0.):
 q,faces=shape()
 s,c=math.sin(math.radians(angle)),math.cos(math.radians(angle))
 m=q.copy()
 m[:,0]=q[:,0]*c-q[:,1]*s;m[:,1]=q[:,1]*c+q[:,0]*s
 return m,faces
# Rest chord of a trailing edge at successive fractions of span.
# The wrist moves forward at mid stroke. The widest part is at the elbow.
@lru_cache(1)
def guides():
 s=np.array([0.,.10,.18,.26,.34,.42,.50,.57,.64,.705,.76,.815,.85,.875,.915,.95,.98,1.])
 v=np.linspace(0.,1.,31)
 u=np.broadcast_to(s[:,None],(len(s),len(v))).copy()
 t=np.broadcast_to(v[None],u.shape)
 span=loft(s,[(0.,-23.,24.),(.13,-33.,27.),(.33,-38.,34.),(.46,-38.,35.),
  (.61,-36.,27.),(.76,-31.,23.),(.89,-28.,21.),(1.,-23.,15.)])
 return u,t,span
def wing(motion,side=1.,closed=False):
 # Projected tip, opening, chord slope, elbow sweep and depth sign.
 # Chord endpoints are not a flat scale of the body. The wrist rotates
 # with the humerus and the long primaries splay in the air.
 dx,dy,width,tilt,sweep=motion
 s,t,c=guides()
 travel=s.copy()
 # Incisions and staggered feather lengths. Four subdivisions to each quill.
 quills=6.
 long=np.array([.885,.932,.952,.978,1.,.986])
 fk=np.minimum((t*quills).astype('int32'),5)
 ratio=t*quills-fk
 growth=long[fk]-.132*(np.abs(2.*ratio-1.)**3.4)
 outside=np.maximum(0.,(s-.79)/.21)
 travel+=(growth-1.)*outside**1.28
 u=travel
 root_y=-7.
 rise=dy-root_y
 # The visible changes of span imply motion along depth; the shoulder remains
 # on the ribcage and the two wings can pass edge-on at different times.
 slope=math.sqrt(max(220.,143.**2-dx*dx-rise*rise))
 yaw=math.radians(tilt)
 turn=yaw*(.18+u*.82)
 f=(c[:,0:1]*(1.-t)+c[:,1:2]*t)
 f*=(1.-s*.56+s*.56*width)*(1.-s*.35+s*.35*width)
 arc=np.sin(np.pi*u)
 center=dx*u**1.14+sweep*arc
 x=center+np.cos(turn)*f
 y=root_y+rise*u+np.sin(turn)*f
 # Sculpt the joint at the bend and the shallow bowed underwing.
 y+=.096*rise*arc*(t-.52)
 z=side*(13.+slope*u+8.6*arc)
 z+=side*(.11*f*(1.-.56*u)+3.6*np.sin(t*np.pi)*arc)
 # Narrow rounded base of the primaries. Local twist separates the long tips.
 x+=np.sin(np.pi*ratio)*outside*1.5
 z+=side*outside*np.cos(2.*np.pi*ratio)*.55
 xyz=np.stack([x,y,z],axis=2)
 f=bridge(s.shape[1],s.shape[0])
 if side<0:f=[r[::-1] for r in f]
 return xyz.reshape(-1,3),f
def outline(xyz):
 rows=xyz.reshape(*guides()[0].shape,3)
 return np.concatenate([rows[:,0],rows[-1,1:],rows[-2::-1,-1],rows[0,-2:0:-1]])
def outlines(p):
 a,l,r=p
 b=body(a)[0].reshape(-1,12,3)
 return [np.vstack((b[:,3],b[::-1,9])),outline(wing(l,1.)[0]),outline(wing(r,-1.)[0])]
def geometry(p):
 return {'Body':body(p[0]),'Near wing':wing(p[1],1.),'Far wing':wing(p[2],-1.)}
