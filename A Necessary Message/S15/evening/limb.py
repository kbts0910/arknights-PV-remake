"""Colour of the solar limb and the contact penumbra on the ridge.

The shapes live in physical coordinates. The first curve is measured
radially around the centre of the sun. The second uses height above the
eastern ridge in three-pixel-wide columns. Sparse exposure readings are
interpolated across the shot. Flying points are excluded from both curves.
"""
from flight import *
SEASONS=[5377,5379,5382,5387,5393,5399,5405,5410,5416,5423,5431,5437,5445,5453,5466,5483,5497,5514,5530,5544,5557,5574,5585,5595,5602,5609,5618]
SX,SY,SR,SB=1363,505,1624,720
ISLAND=np.s_[SY-AIR[1]:SB-AIR[1],SX-AIR[0]:SR-AIR[0]]
V,U=np.indices((SB-SY,SR-SX),dtype='float32');V+=SY;U+=SX
SECTORS=16
SPACING=3
DIST=np.arange(-31.,34.,1.,dtype='float32')
HEIGHT=np.arange(-33.,34.,1.,dtype='float32')
COLUMN=np.arange(1367.,1618.,SPACING,dtype='float32')
@functools.lru_cache(1)
def aircels():return Scene([AINK/'layers.json'],0,1080)
def ink_mask(n):
 a=np.zeros(V.shape,'uint8')
 for obj,p in aircels().byframe.get(n,[]):
  pic=textures.get(obj['file'])
  l,t=round(p[0]-SX),round(p[1]+256-SY)
  paste(a,pic[:,:,3],(l,t,l+pic.shape[1],t+pic.shape[0]))
 return fade(c.dilate(a,None,iterations=3).astype('float32'),4.,28.)
def relative(n):
 cx,cy,r=position(n)
 dx,dy=U-cx,V-cy
 rad=np.hypot(dx,dy)
 # The ridge moves behind the tree at the much slower registration rate.
 x,y=recover(n,MOTION['EastRidge'],U,V)
 height=(y-np.minimum(skyline('EastRidge',x),skyline('LowPass',x)))*radial(n,MOTION['EastRidge'])
 return rad-r,height
def edgegate(n,d,h):
 return fade(abs(d),30.,14.)*fade(h,-1.,-6.)
def horizon(n,d,h):
 return fade(abs(h),32.,13.)*fade(abs(U-1496.),119.,86.)*fade(V,719.,713.)
def surface(n,ring,crest):
 d,h=relative(n)
 cx,cy,r=position(n)
 # Interpolate across the angular seam without crossing either radial end.
 theta=np.mod(np.arctan2(V-cy,U-cx)/(2.*np.pi),1.)*SECTORS
 sheet=np.concatenate([ring[-2:],ring,ring[:2]],axis=0)
 a=remap(sheet,d-DIST[0],theta+2.)*edgegate(n,d,h)[:,:,None]
 b=remap(crest,(U-COLUMN[0])/SPACING,h-HEIGHT[0])*horizon(n,d,h)[:,:,None]
 return a,b
def model(n):
 base=paper('air',n)[ISLAND].astype('float32')
 src=take(n,(SX,SY,SR,SB)).astype('float32')
 deficit=src-base
 d,h=relative(n)
 blocker=ink_mask(n)
 # Keep the bottom-left limb sharper as the solar disc descends. Resolve
 # angular variation but average over a full 22.5 degree arc to avoid
 # attaching grains of moving ink to the solar surface.
 cx,cy,r=position(n)
 theta=np.mod(np.arctan2(V-cy,U-cx)/(2.*np.pi),1.)*SECTORS
 ir=np.rint(d-DIST[0]).astype('int32')
 ia=np.rint(theta).astype('int32')%SECTORS
 valid=(ir>=0)&(ir<len(DIST))&(h<-4.)&(blocker<.13)
 indices=(ir[valid]+ia[valid]*len(DIST))
 def angular_average(weight):
  values=np.bincount(indices,weight,minlength=SECTORS*len(DIST)).reshape(SECTORS,len(DIST))
  v=np.concatenate([values[-3:],values,values[:3]],axis=0)
  return c.GaussianBlur(v,(5,7),.69,sigmaY=.86)[3:-3]
 mass=angular_average(np.ones(len(indices)))
 ring=np.stack([angular_average(np.clip(deficit[:,:,k][valid],-24.,24.))/np.maximum(mass,1.35) for k in range(3)],axis=2).astype('float32')
 rem=deficit-surface(n,ring,np.zeros((len(HEIGHT),len(COLUMN),3),'float32'))[0]
 # Sample in ridge-local coordinates to avoid blurring the crest over time.
 power=1.-blocker
 u=np.arange(COLUMN[0],COLUMN[-1]+1.,1.,dtype='float32')
 x,_=recover(n,MOTION['EastRidge'],u,0.)
 _,y=project(n,MOTION['EastRidge'],x,np.minimum(skyline('EastRidge',x),skyline('LowPass',x)))
 t=y[None,:]+HEIGHT[:,None]
 curve=remap(rem,np.broadcast_to(u,t.shape)-SX,t-SY)
 w=unit(remap(power,np.broadcast_to(u,t.shape)-SX,t-SY))
 level=c.GaussianBlur(curve*w[:,:,None],(13,7),1.72,sigmaY=.82)
 amount=c.GaussianBlur(w,(13,7),1.72,sigmaY=.82)
 crest=level/np.maximum(.013,amount[:,:,None])
 data=crest[:,::SPACING]
 return ring,data
def sample():
 marks=[];layers=[]
 for n in SEASONS:
  a,b=model(n)
  marks.append(a);layers.append(b)
  print(n,round(abs(a).max(),1),round(abs(b).max(),1),flush=True)
 np.savez_compressed(D/'penumbra.npz',dates=SEASONS,ring=marks,crest=layers,radius=DIST,y=HEIGHT,x=COLUMN,theta=np.arange(SECTORS)*360./SECTORS)
@functools.lru_cache(1)
def parameters():
 p=np.load(D/'penumbra.npz')
 return [PchipInterpolator(p['dates'],p[k],axis=0,extrapolate=False) for k in ('ring','crest')]
def bezels(n):
 base=paper('air',n)[ISLAND].copy()
 a,b=surface(n,*[f(n).astype('float32') for f in parameters()])
 for key,s in [('Limb',a),('Penumbra',b)]:
  if abs(s).max()<1.5:continue
  mark=veil(base.astype('float32'),s)
  if mark[:,:,3].max()<3:continue
  over(base,mark)
  yield key,mark
def mount_sun():
 st=stack(PLANET)
 for n in range(SCENERY,5619):
  for key,mark in bezels(n):
   stamp(st,key+'_'+str(n),mark,18.15 if key=='Limb' else 18.31,n,x=SX,y=SY,pad=1)
  if n%30==1:print(n,len(st.layers),flush=True)
 st.dump()
 print('Limb and penumbra',len(st.layers),flush=True)
def diagnostics():
 sc=Scene([PLANET/'layers.json',AINK/'layers.json'],0,1080)
 tiles=[]
 for n in [5377,5390,5406,5424,5436,5458,5477,5506,5516,5548,5577,5597]:
  base=paper('air',n)
  ref=take(n,AIR)
  shots=[]
  for q in [aircels(),sc]:
   out=base.copy()
   for obj,p in q.byframe.get(n,[]):
    draw(out,textures.get(obj['file']),[p[0]-AIR[0],p[1]-AIR[1],*p[2:]],0)
   shots.append(out[ISLAND])
  truth=ref[ISLAND]
  e0,e1=[c.absdiff(truth,p) for p in shots]
  print('Sun',n,round(e0.mean(),3),round(e1.mean(),3),e0.max(),e1.max(),flush=True)
  tile=np.hstack([truth,shots[0],shots[1],u8(e1*6.)])
  c.putText(tile,str(n),(6,18),0,.49,(218,225,239),1,c.LINE_AA)
  tiles.append(tile)
  if len(tiles)==4:
   save(R/f'Corona_{n}.jpg',np.vstack(tiles));tiles=[]
if __name__=='__main__':
 if 'edit' not in sys.argv:sample()
 mount_sun()
 diagnostics()
