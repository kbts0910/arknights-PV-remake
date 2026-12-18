"""Per-bird materials and projection into the aperture.

On the light side of the clouds the wash turns orange. Each shadow gets
one base colour, one rim-light colour and a changing transparency.
Subpixel shifts are evaluated before depth-of-field filtering.
"""
from .distance import *
from .entrance import entrant,ENTRANCE
from scipy.ndimage import median_filter
from functools import lru_cache
SHOTS=list(GUIDES)+['Wind%02d'%(i+1) for i in range(len(DISTANT))]
def smid(k):return int(k[4:])-1
def first(k):return ENTRANCE[k][0][0] if k in ENTRANCE else START[k] if k in START else SM_FIRST
def path(k,n):return entrant(k,n) if k in ENTRANCE else bird(k,n) if k in GUIDES else member(smid(k),n)
def level(k,n):return strength(k,n) if k in GUIDES else smguide(smid(k),n)[3]
def defocus(k,n):
 # In-focus plane rises through the lower flock before leaving the shot.
 near=knots(n,[(3740,2.45),(3762,2.),(3794,1.48),(3820,.61),(3848,.49),(3857,.7),(3864,1.47),(3870,2.57),(3884,4.2),(3892,5.85),(3901,8.65),(3911,13.1)])
 if k=='Lead':return near
 if k in ('North','South'):return .42+near*.88
 if k in ENTRANCE:return 1.08+near*.56+7.15*ease(n,3897,3911)
 if k=='East':return .85+near*.72
 return .3+near*.85
def feather(m,w):
 if w<.12:return m
 if w<3.8:return c.GaussianBlur(m,(0,0),w,borderType=c.BORDER_CONSTANT)
 h,a=m.shape[:2]
 r=min(4.,w/2.18)
 v=c.resize(m,(max(1,round(a/r)),max(1,round(h/r))),interpolation=c.INTER_AREA)
 b=c.GaussianBlur(v,(0,0),w/r,borderType=c.BORDER_CONSTANT)
 return c.resize(b,(a,h),interpolation=c.INTER_LINEAR)
def stamp(k,n,mask=False):
 d=path(k,n)
 cx,cy,s=d[:3]
 b=defocus(k,n)
 raw=footprint(d[3:])
 # Supersample before remapping the smaller silhouettes.
 a=raw
 if s<.81:
  a=feather(raw,.35/s)
 margin=ceil(b*3.62)+(10 if k in GUIDES else 3)
 x=math.floor(cx-142*s-margin);y=math.floor(cy-154*s-margin)
 w=ceil(284*s+2*margin+2);h=ceil(308*s+2*margin+2)
 T=np.float32([[s,0,cx-x-142*s],[0,s,cy-y-154*s]])
 solid=c.warpAffine(a,T,(w,h),flags=c.INTER_LINEAR)
 r=feather(solid,b)
 u=max(x,0);v=max(y,0);U=min(x+w,1920);V=min(y+h,816)
 if u>=U or v>=V:return None
 box=(slice(v,V),slice(u,U))
 sl=(slice(v-y,V-y),slice(u-x,U-x))
 if mask:return box,solid[sl],r[sl]
 return box,r[sl]
def sample(q,k,n,ban):
 info=stamp(k,n,True)
 if info is None:return [0.,0.,0.,0.,0.,0.,0.,0.]
 box,body,alp=info
 c0=q[box]
 valid=ban[box]<.5
 if k in GUIDES:
  ring=c.dilate(body,np.ones((39,39),'uint8'))
  clear=c.erode(body,np.ones((5,5),'uint8'))
  outer=(ring>0)&(alp<21)&valid
  inner=(clear>=211)&(alp>125)&valid
  sz=1600.
 else:
  ring=c.dilate(body,np.ones((15,15),'uint8'))
  outer=(ring>0)&(alp<24)&valid
  inner=(body>=177)&(alp>109)&valid
  sz=65.
 # Use the median to exclude foreground snow and the neighbouring birds.
 if not inner.any() or not outer.any():
  bg=np.median(c0.reshape(-1,3),axis=0)
  return [*bg,*bg,0.,0.]
 f=c0[inner];g=c0[outer]
 fg=np.median(f,axis=0)
 bg=np.median(g,axis=0)
 # Correct the change of illumination across a large wing. The correction
 # is limited because the watercolour wash often contains isolated glints.
 if k in GUIDES and min(len(f),len(g))>=260:
  Y,X=np.where(outer);sy,sx=np.where(inner)
  G=np.stack([X-X.mean(),Y-Y.mean(),np.ones_like(X)],1)
  # Least squares, rejecting deep shadows in the annulus.
  A=np.linalg.lstsq(G[::3],g[::3].astype(float),rcond=None)[0]
  v=np.array([np.median(sx)-X.mean(),np.median(sy)-Y.mean(),1.])
  bg+=np.clip(v@A-bg,-10.,10.)
 opacity=np.median(alp[inner])/255.
 coverage=unit(min(len(f),len(g))/sz)
 return [*bg,*fg,opacity,coverage]
def calibrate():
 values=np.zeros((len(SHOTS),3912-3726,8))
 for n in range(3726,3912,2):
  ban=avoid(n,8+round(ease(n,3880,3911)*14.))
  q=frame(n)
  for i,k in enumerate(SHOTS):
   if n<first(k):continue
   values[i,n-3726]=sample(q,k,n,ban)
  if n%20==0:print(n,flush=True)
 np.save(Q/'colours.npy',values)
def info():
 a=np.load(Q/'colours.npy')
 for k in [*GUIDES,'Wind01','Wind09','Wind13','Wind16','Wind18','Wind23']:
  print(k)
  for n in range(3730,3912,18):
   if n<first(k):continue
   v=a[SHOTS.smid(k),n-3726]
   bg=v[:3];fg=v[3:6]
   l=(bg-fg)@np.array([.114,.587,.299])
   print(n,*bg.round().astype(int),'/',*fg.round().astype(int),round(l,1),round(level(k,n),1),v[6:].round(2))
# These are nominal fades before sampling the surrounding wash. A material
# never inherits a large opaque cut-out from a compressed source frame.
def suggested(k,n):
 if k in START:return level(k,n)
 j=smid(k);x,y,w,vx,vy,phase,power,bank,faint=DISTANT[j]
 rise=3792 if x<460 else 3770 if x<555 else 3800 if x<1380 else 3752
 return power*ease(n,rise-12,rise+28)
@lru_cache(None)
def shade(k):
 a=np.load(Q/'colours.npy')[SHOTS.index(k)]
 inds=np.arange(first(k)+(first(k)%2),3912,2)
 y=a[inds-3726];bg=y[:,:3];fg=y[:,3:6];p=y[:,6];good=y[:,7].copy()
 G=bg[:,1]
 dg=bg[:,1]-fg[:,1]
 actual=(bg-fg)@np.array([.114,.587,.299])/np.maximum(.54,p)
 ideal=np.array([suggested(k,n) for n in inds])
 good*=unit((p-.19)*2.55)*unit((idealdiff(ideal,actual,k)))
 # Low-confidence shadows are carried across the moving type by the camera,
 # with an independent opacity constraint to prevent flicker.
 if k=='Edge':good*=.4
 if k=='South':good*=ease(inds,3797,3818)
 if k=='Lead':good*=(1.-.58*ease(inds,3882,3893))
 if k not in GUIDES:good*=1.-.36*ease(inds,3870,3888)
 std=2.38 if k in GUIDES else 2.26
 def low(v):return gaussian_filter1d(v,std,mode='nearest',axis=0)
 ww=low(good)
 mean=low(good*actual)/np.maximum(.21,ww)
 trust=unit(ww*1.37)*(.74 if k in GUIDES else .68)
 dom=ideal*(1.-trust)+mean*trust
 fav=unit((G-75.)/132.)
 # Atmosphere colour, with a distinctly darker red above the horizon.
 den=low((bg[:,0]>5.).astype(float))
 sky=low(bg)/np.maximum(.01,den)[:,None]
 some=np.flatnonzero(den>.35)
 if len(some):
  sky=np.array([np.interp(inds,inds[some],row[some]) for row in sky.T]).T
 else:sky[:]=[73.,176.,236.]
 high=unit((sky[:,1]-77.)/129.)
 base=np.stack([27.+high*3.,16.+high*8.,171.+high*47.],1)
 if k in ('Edge','East'):base[:,2]+=10.
 if k=='Near':base[:,2]-=4.
 if k not in GUIDES:base[:,2]+=6.
 reduction=np.maximum(22.,(sky-base)@np.array([.114,.587,.299]))
 value=unit(dom/reduction)
 if k not in GUIDES:
  value*=1.-.09*ease(inds,3885,3911)
 v=np.c_[base,np.minimum(.97,low(value))]
 t=np.arange(first(k),3912)
 return np.column_stack([np.interp(t,inds,row) for row in v.T])
def idealdiff(base,actual,k):
 return (1.63-np.abs(actual-base)/(base*.59+9.)).clip(0.,1.)
def model(k,n):
 if k=='Near':
  val=knots(n,[(3871,0.),(3876,.14),(3881,.24),(3892,.31),(3899,.26),(3911,.21)])
  return 29.,33.,213.,val
 if k=='Edge':
  val=knots(n,[(3834,0.),(3840,.18),(3847,.31),(3860,.41),(3884,.48),(3898,.38),(3911,.15)])
  return 24.,19.,184.,val
 return shade(k)[n-first(k)]
def reflection(k,n,box,b,alpha):
 # Shallow sun glancing off the nape and the closer wing. It survives
 # briefly when the body passes under the falling stroke.
 if k not in ('Lead','East','Edge','Near'):return
 x,y,s,angle,*rest=path(k,n)
 v,u=np.indices(alpha.shape,'float32')
 u=(u+(box[1].start-x))/s
 v=(v+(box[0].start-y))/s
 a=math.radians(angle);h=(v*np.cos(a)-u*np.sin(a))
 w=(u*np.cos(a)+v*np.sin(a))
 line=-11.-.086*w+4.3*np.exp(-((w-40.)/8.)**2)
 gain=0.
 if k=='East':
  gain=knots(n,[(3726,.25),(3744,.29),(3760,.75),(3787,.22),(3806,.69),(3826,.94),(3842,.41),(3859,.53),(3871,.95),(3880,.57),(3892,.4),(3901,.25),(3911,.0)])
 elif k=='Lead':
  gain=knots(n,[(3740,.05),(3771,.11),(3794,.17),(3826,.075),(3842,.27),(3857,.41),(3871,.29),(3891,.16),(3911,.0)])
 else:gain=.074
 gain*=.69+.31*math.sin(draw_no(n)*.199+1.1)
 stripe=np.exp(-((h-line)/(2.6 if k=='Lead' else 3.9))**2)
 stripe*=unit((w+26.)/43.)*unit((81.-w)/23.)*gain
 if k=='East':
  secondary=np.exp(-((v+39.+.31*u)/4.8)**2)*unit((u+4.)/30.)*unit((82.-u)/27.)
  stripe+=secondary*.45*ease(n,3852,3872)
 stripe*=unit(alpha*3.85)
 stripe=feather(stripe,defocus(k,n)*.81)
 b+=(np.array([121.,235.,253.],'float32')-b)*stripe[:,:,None]
def pigment(k,n):
 bb,gg,rr,value=model(k,n)
 if value<.008:return
 pack=stamp(k,n)
 if pack is None:return
 box,alp=pack
 alpha=alp.astype('float32')/255.
 colour=np.empty((*alpha.shape,3),'float32');colour[:]=[bb,gg,rr]
 if k in GUIDES:
  x,y,s=path(k,n)[:3]
  loc=(np.arange(alp.shape[0])+box[0].start-y).astype('float32')[:,None]
  light=unit(.48+loc/(148.*s))
  colour[:,:,2]+=(light-.48)*18.
  colour[:,:,1]+=(light-.48)*28.
  reflection(k,n,box,colour,alpha)
  # Fine granulation is stationary in the wet area, separate from the lens dust.
  gen=np.random.default_rng(797*SHOTS.index(k)+draw_no(n))
  texture=gen.standard_normal(alpha.shape,'float32')
  alpha*=1.+texture*(.051-.039*ease(n,3855,3880))
  colour+=texture[:,:,None]*(3.3-2.2*ease(n,3860,3880))
 a=u8(alpha*(255.*value))
 i,j,w,h=c.boundingRect(a)
 if not w:return
 out=np.dstack([u8(colour[j:j+h,i:i+w]),a[j:j+h,i:i+w]])
 return box[1].start+i,box[0].start+j,out
def merge(pieces):
 if len(pieces)==1:return pieces[0]
 x0=min(x for x,y,a in pieces);y0=min(y for x,y,a in pieces)
 w=max(x+a.shape[1] for x,y,a in pieces)-x0;h=max(y+a.shape[0] for x,y,a in pieces)-y0
 T=np.zeros((h,w,4),'float32')
 for x,y,q in pieces:
  x-=x0;y-=y0
  s=T[y:y+q.shape[0],x:x+q.shape[1]]
  a=q[:,:,3:4].astype('float32')/255.
  s*=(1.-a);s[:,:,:3]+=q[:,:,:3]*a;s[:,:,3:4]+=a
 T[:,:,:3]/=np.maximum(1.e-5,T[:,:,3:4]);T[:,:,3]*=255.
 return x0,y0,u8(T)
FAMILIES={k:[k] for k in GUIDES}
FAMILIES.update({
 'West':['Wind%02d'%k for k in [1,2,3,4,5,6,7,8,9,24,25,26]],
 'Cross':['Wind%02d'%k for k in [10,11,12,13,14,15]],
 'Dawn':['Wind%02d'%k for k in [16,17,18,19,27,28]],
 'Sun':['Wind%02d'%k for k in [20,21,22,23]]})
def flight():
 out=Stack(AERIAL,3726,3911)
 for n in exposures(3726,3912):
  for i,(name,family) in enumerate(FAMILIES.items()):
   pieces=[]
   for k in family:
    if n<first(k):continue
    p=pigment(k,n)
    if p is not None:pieces.append(p)
   if not pieces:continue
   x,y,a=merge(pieces)
   out.still(f'{name}_{n}',a,105-i,n,repeat(n),x=x,y=y)
  if n%10==0:print(n,flush=True)
 out.dump()
 print('flight',len(out.layers),flush=True)
if __name__=='__main__':
 if 'measure' in sys.argv:calibrate()
 if 'info' in sys.argv:info()
 if 'brush' in sys.argv or len(sys.argv)==1:flight()
