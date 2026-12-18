"""Render the two meshes from the foot camera. The ice pass and the hem are separate."""
from .ice import *
OUTPUT=D/'boots'
OUTPUT.mkdir(exist_ok=True)
def vignette(n):
 return interp(n,2394,0.,2400,0.,2403,.69,2407,.84,2412,.90,2419,1.,2438,1.,2455,1.04,2464,1.,2481,1.06)
def focus(n,side):
 if side:
  return interp(n,2394,.58,2409,.45,2412,.73,2415,2.,2418,3.24,2422,2.75,2426,1.4,
              2428,1.,2431,1.65,2436,1.45,2440,.7,2454,.68,2458,.86,2463,1.14,2468,2.64,2472,2.55,
              2477,1.37,2481,1.68)
 return interp(n,2394,.65,2409,.55,2413,.59,2429,.72,2436,.86,2440,1.96,2444,2.65,2449,1.62,
             2452,1.35,2457,1.76,2462,1.15,2465,.68,2481,.76)
def displacements(n):
 t0=n-1
 while t0>=2394 and step(t0)==step(n):t0-=1
 t1=n+1
 while t1<2482 and step(t1)==step(n):t1+=1
 return (feet(min(2481,t1))-feet(max(2394,t0)))*.5
def exposure(n,side):
 # An 18 degree shutter on the steps, longer at the top of each kick.
 p=feet(n)[side]
 d=displacements(n)[side]
 shift=(.036+.046*ease(p[3],4,52))*(.87 if n<2410 else 1.)
 if np.linalg.norm(d[:2])<15 and abs(d[3])<3:return [(p,1.)]
 return [(p-shift*d,.22),(p,.56),(p+shift*d,.22)]
def enamel(m,n):
 # Surface highlights belong to the geometry. A thin blue rim on leather
 # comes from the reflected snow field, increasing toward its horizon.
 C=m.C.copy()
 x,y,z=m.P.T
 skin=(C[:,2]>109.)
 C[~skin,:]+=np.array([3.,2.,.5])
 C[~skin,:]+=unit((z[~skin]-225)/84)[:,None]*np.array([3.,1.,0.])
 C[skin,:]+=np.array([0,1,3])
 for name,i,j in m.parts:
  if name.startswith('09'):C[i:j]*=1.008
  if name.startswith('01'):
   wet=unit((17.-z[i:j])/13.)
   C[i:j]+=wet[:,None]*np.array([31.,39.,31.])
  if name.startswith('02'):
   # Collected snow inscribes an irregular stipple across the outsole.
   wet=unit((16.-z[i:j])/13.)*unit((y[i:j]-59.)/23.)
   C[i:j]+=wet[:,None]*np.array([23.,32.,27.])
 C+=np.sin(x*1.7+y*.82+z*.38).astype('float32')[:,None]*1.5
 warm=vignette(n)
 return (C*warm+np.array([26.,18.,20.],np.float32)*(1.-warm)).astype('float32')
def bounds(v):
 xy=np.vstack([a[:,:2] for a in v])
 x,y=np.maximum([0,0],np.floor(xy.min(0)).astype(int)-22)
 u,w=np.minimum([1920,816],np.ceil(xy.max(0)).astype(int)+22)
 return int(x),int(y),int(u-x),int(w-y)
def isotropic(im):
 # Tint rim by proximity to the exposed surface. Additional geometric piping is in the mesh.
 alpha=im[:,:,3].copy()
 return c.distanceTransform((alpha>0).astype(np.uint8),c.DIST_L2,3)
@functools.lru_cache(2)
def st(side):
 m=model(bool(side),True)
 out=np.empty_like(m.C)
 out[:,0]=m.P[:,0]*1.7+127.
 out[:,1]=m.P[:,2]*.67
 for name,i,j in m.parts:out[i:j,2]=int(name[:2])*20
 return out
def finish(n,side,raw,zbuf,box,k,uv):
 x,y,w,h=box
 a=raw[:,:,3].astype('float32')/255.
 col=raw[:,:,:3].astype('float32')
 Y,X=np.mgrid[y:y+h,x:x+w].astype('float32')
 depth=c.resize(zbuf,(w,h),interpolation=c.INTER_NEAREST)
 gate=(depth<6000).astype('float32')*a
 z=-depth*(np.float32(np.sin(level))+C*(Y-CY)/F)
 skin=unit((col[:,:,2]-92.)/36.)
 u=(uv[:,:,0].astype('float32')-127.)/1.7
 v=uv[:,:,1].astype('float32')/.67
 tag=np.rint(uv[:,:,2]/20.).astype(np.int32)
 # Gouache toning attached to the leather, with a light seam running along the heel counter.
 seam=unit((v-18.)/34.)*unit((192.-v)/23.)*np.exp(-((abs(u)-(14.+.177*v))**2)*.31)*(tag!=8)
 seam=np.maximum(seam,unit((183.-v)/60.)*np.exp(-(abs(u)-.168*v-9.2)**2*.26)*(tag!=8))
 col+=seam[:,:,None]*np.array([16.,15.,10.])
 leather=(tag!=8)&(tag!=9)
 fade=unit((v-68.)/126.)*unit((300.-v)/46.)*leather
 grain=(np.cos(u*.13+v*.018)+.92*np.sin(u*.29-v*.021)+.43*np.sin(u*.615+.02*v))*fade
 col+=grain[:,:,None]*np.array([1.7,1.28,1.12])
 col+=np.exp(-((u-12.+v*.13)**2)/196.)[:,:,None]*leather[:,:,None]*np.array([4.,2.,1.])
 # Glints on the cuffs and the little corner fastenings.
 trim=(tag==5)|(tag==7)
 col+=trim[:,:,None]*unit((abs(u)-38)/12.)[:,:,None]*np.array([13.,13.,8.])
 col-=((tag==1)|(tag==2))[:,:,None]*np.array([6.,5.,4.])
 col-=((tag==6)|(tag==3))[:,:,None]*np.array([3.,1.,1.])
 col-=skin[:,:,None]*np.array([2.,4.,6.])
 dy=unit((Y-23.)/214.)
 edge=isotropic(raw)
 # Tight silver stroke, lit softly on only part of each contour.
 stair=unit((Y-68.)/341.)
 rim=np.exp(-.57*edge)
 rim*=unit(.53+np.sin(X*.045+Y*.023)*.19+.19*stair+.25*np.cos(X*.031-Y*.01))
 rim*=interp(n,2394,.14,2405,.72,2412,1.,2415,1.27,2420,.93,2426,1.0)
 rim*=1.-.74*skin
 rim*=1.28+.38*np.cos(.17*X-.084*Y)+.32*np.sin(1.7*Y+.57*X)
 col+=rim[:,:,None]*np.array([128.,152.,126.])
 # Ice on the heel and tread, retained during the swing.
 p=feet(n)[side]
 high=unit((z+PLANE)/18.)
 normY=(Y-p[1])/p[2]
 normX=(X-p[0])/p[2]
 ice=unit((12.-PLANE-z)/17.)
 ice*=gate
 pat=.43+.28*np.sin(1.88*normX+normY*.64)*np.sin(normY*.89-normX*.3)+.24*np.cos(normX*.44+X*.032)
 ice=unit(ice*pat*.27)
 heel=unit((24.-v)/18.)*(tag==1)
 tread=unit((10.-v)/7.)*(tag==2)
 raw_streak=.47+.29*np.cos(u*.82+v*.19)+.24*np.sin(u*.38-v*.23)
 raw_streak+=.24*np.sin(u*1.45-v*.85)+.19*np.cos(u*3.11-v*2.4)
 swing=.075+.91*ease(p[3],4,41)
 ice=unit(ice+raw_streak*swing*(.49*heel+.47*tread))*gate
 ice+=unit((13.-v)/13.)*(tag==2)*unit(.53+.4*np.cos(u*.72)+.20*np.sin(u*2.37)+.19*np.cos(Y*.29+X*.73))*swing*.34
 ice=unit(ice)
 dirt=unit((20.-v)/18.)*swing*(tag==2)
 ice=unit(ice+.062*dirt)
 col=col*(1.-ice[:,:,None])+ice[:,:,None]*np.array([136.,138.,102.])
 col+=dirt[:,:,None]*np.array([9.,3.,1.])
 col-=unit((16.-v)/12.)[:,:,None]*(tag==1)[:,:,None]*np.array([6.,6.,4.])
 # Diffuse ascending mist along the edge of the water.
 amount=.115*unit((Y-383.)/365.)+(.04 if side==0 and n<2420 else .0)
 col=col*(1.-amount[:,:,None])+amount[:,:,None]*np.array([108.,114.,97.])
 # Particles are external to the model. Only the wet seam is broken up here.
 a*=1.-unit((-z-PLANE+3.)/11.)*gate*unit(pat)
 a*=1.-unit((7.-v)/12.)*((tag==1)|(tag==2))*unit((2.-p[3])*.35)*.48
 if n<2414:
  # The criss-cross straps arrive before the light on the skin.
  ref=ease(n,2406,2412)
  rel=unit((raw[:,:,2].astype('float32')-65.)/91.)
  col=col*(1.-rel[:,:,None]*(1.-ref))+np.array([32.,21.,19.])*rel[:,:,None]*(1.-ref)
  a*=1.-np.maximum(rel,(tag==8)*1.)*(1.-ref)*ease(n,2411,2407)
 # Slightly warm light leaking along the edge of the shoe.
 if n<2407:
  gain=ease(n,2399,2405)
  col=col*gain+np.array([34.,27.,28.])*(1.-gain)
 return np.dstack([col*np.minimum(1.,a[:,:,None]),a])
def boot(n,side,k=2,exact=True):
 m=model(bool(side),True);C=enamel(m,n)
 poses=exposure(n,side) if exact else [(feet(n)[side],1.)]
 vv=[pose(m,p) for p,w in poses]
 box=bounds(vv);x,y,w,h=box
 comp=np.zeros((h,w,4),'float32')
 for v,(_,power) in zip(vv,poses):
  im,zbuf=raster(v,C,m.T,x,y,k,w*k,h*k)
  a=premul(im,k)
  uv,_=raster(v,st(side),m.T,x,y,1,w,h)
  comp+=finish(n,side,a,zbuf,box,k,uv).astype('float32')*power
 out=diffused(comp,focus(n,side))
 out[:,:,:3]/=np.maximum(out[:,:,3:],.0001)
 out[out[:,:,3]<.002]=0
 out[:,:,3]*=255.
 return u8(out),x,y
def overlay(n,background=None,exact=False):
 background=np.full((816,1920,3),(163,171,171),'uint8') if background is None else background.copy()
 p=feet(n)
 for j in np.argsort(p[:,2]):
  b,x,y=boot(n,j,2,exact)
  h,w=b.shape[:2]
  over(background[y:y+h,x:x+w],b)
 return background
def proof():
 sky=Scene([DICE/'layers.json',D/'thorns/layers.json'])
 nlist=[2413,2419,2422,2427,2434,2444,2452,2463,2467,2476]
 for n in nlist:
  render=overlay(n,sky.render(n),True)
  save(Q/f'paint_{n}.jpg',np.hstack([sample(n)[:,625:1296],render[:,625:1296]]))
  print(n,flush=True)
if __name__=='__main__':proof()
