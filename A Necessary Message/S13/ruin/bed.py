"""World-space underpainting, estimated from exposed fragments of floor and masonry."""
from depth import *
from shards import moving
def near(f):
 # Out-of-focus edges travel on a different path from the in-focus foil.
 moving(f,'ShadowChip',144,{4714:[85,625,1.,-3],4754:[239,493,1.,0],4789:[358,398,1.,0],4809:[419,351,1.01,3]},
    [-139,-36,-92,-81,44,-76,140,-1,127,76,26,110,-124,81],19.)
 moving(f,'TopChip',147,{4714:[331,273,1.,-1],4754:[457,180,1.,0],4789:[565,112,1.,1],4809:[647,69,1.,3]},
    [-85,16,-32,-73,95,-13,68,56,-50,74],8.)
 moving(f,'GoldChip',157,{4714:[698,691,1.,0],4754:[861,600,1.,0],4774:[941,549,1.,-5],4809:[1074,494,1.05,-7]},
    [-113,41,-105,-40,-49,-119,59,-98,121,-31,75,113,11,137,-88,82],7.)
 moving(f,'Turn',152,{4714:[896,793,1.,-2],4754:[1023,705,1.,0],4789:[1156,620,.99,-2],4809:[1226,583,1.01,-1]},
    [-95,-41,-26,-60,76,-36,109,22,23,58,-62,43],5.)
 moving(f,'ShadowFoot',145,{4714:[220,1094,1.,0],4754:[355,980,1.,0],4789:[511,890,1.,1],4809:[591,827,1.,3]},
    [-91,-99,78,-82,129,13,65,124,-127,57],11.)
 moving(f,'Pin',141,{4714:[291,558,1.,0],4754:[451,453,1.,0],4789:[579,349,1.,1],4809:[648,289,1.,1]},
    [-46,-51,47,-53,47,45,-36,46],8.)
def material(n,skip=()):
 f=Forms(n)
 for label,(z,points) in PIECES.items():
  if label in skip:continue
  if z>26:f.add(label,z,worldshape(label,n),2.3)
 near(f)
 return f
TERRAIN=('Armature','Floor','South','Cast')
PAD=(215,158)
SIZE=(2350,1396)
def extended(name):
 return poly(outline(name),2.,(SIZE[1],SIZE[0]),offset=(-PAD[0],-PAD[1]))
def world(name,n):
 w=homogeneous(move(name,n))
 return w@np.array([[1.,0.,-PAD[0]],[0.,1.,-PAD[1]],[0.,0.,1.]])
def film(name,n,xy):
 return project(xy,move(name,n))
def mosaic():
 # The first, center and last views expose different borders. Do not bake
 # the glyphs, cast stones or the revolving front chip into the sediment.
 src=full(ANCHOR)
 f=material(ANCHOR)
 nearhole=f.broad(1)
 patch=weighted(src,1-grow(nearhole,6),9,(30.,19.,8.,4.,2.3))
 sample=fit(src,1./3)
 neutral=fit(patch,1./3)
 muted=fade(np.max(sample,axis=2).astype('float32'),63,26)
 m=blur(1.-f.broad(3).astype('float32'),3.)*muted
 sky=weighted(sample,m,2,(18.,8.,3.6,1.75))
 sky=u8(.7*sky+.3*neutral)
 base=c.resize(sky,(1920,1080),interpolation=c.INTER_LINEAR)
 shade=c.copyMakeBorder(base,PAD[1],PAD[1],PAD[0],PAD[0],c.BORDER_REPLICATE)
 area=np.zeros(shade.shape[:2],'uint8')
 dyes=shade.copy()
 for n,pic in frames([4714,4741,4754,4760,4809]):
  hidden=grow(material(n).broad(1),3)
  if n==ANCHOR:factor=240
  elif n==4760:factor=190
  else:factor=150
  if n==4809:
   # Only the newly exposed left edge is useful once the blue band enters.
   hidden[:577]=1
   hidden[:,245:]=1
  leave=np.uint8((1-hidden)*factor)
  leave[:6]=leave[-6:]=0;leave[:,:6]=leave[:,-6:]=0
  H=world('Floor',n)
  w=c.warpAffine(leave,H[:2],SIZE,flags=c.INTER_NEAREST|c.WARP_INVERSE_MAP)
  front=w>area
  incoming=c.warpAffine(pic,H[:2],SIZE,flags=c.INTER_CUBIC|c.WARP_INVERSE_MAP)
  dyes[front]=incoming[front]
  area[front]=w[front]
 return shade,dyes,area
def similarity(name,n,x,y,pivot):
 H=world(name,n)
 m=H[:2,:2]
 cos=(m[0,0]+m[1,1])*.5;sin=(m[0,1]-m[1,0])*.5
 s=np.hypot(cos,sin);rotation=np.degrees(np.arctan2(sin,cos))
 A=np.array([[cos,sin],[-sin,cos]])
 place=m@pivot+H[:2,2]+A@(np.float64([x,y])-pivot)
 return [n,*place,s,1.,rotation]
def terrain():
 folder=D/'terrain'
 st=stack(folder,LO,HI)
 shade,dyes,area=mosaic()
 light=fit(shade,1./9)
 # A coarse moving wash carries no opaque full-size source art.
 keys=[]
 for n in range(LO,HI+1):
  x,y=world('Floor',n)[:2,2]
  keys.append([n,x+4,y+4,9.,1.,0.])
 st.track('FallenNight',light,3,keys)
 full=blur(np.float32(area>0),2.2)
 full*=fade(np.arange(SIZE[0],dtype='float32')[None,:],PAD[0]-92.,PAD[0]+25.)
 pigment=mattecut(dyes,shade,full,threshold=2.4,allow=.012)
 work=Cuts(st,LO,HI,pigment,'Fallen')
 for name in reversed(TERRAIN):
  work.cut(name,PIECES[name][0],gate=extended(name))
 pivots={'Armature':[1500,235],'Floor':[448,221],'South':[960,982],'Cast':[1292,759]}
 for o in st.layers[1:]:
  label=o['name'].split('_')[0].removeprefix('Fallen')
  _,x,y,*_=o['keys'][0]
  p=np.float64(pivots[label])+np.float64(PAD)
  keys=[similarity(label,n,x,y+256,p) for n in range(LO,HI+1)]
  for key in keys:key[2]-=256.
  o['keys']=[floats(k) for k in keys]
 st.dump()
 print('bed',[(o['name'],o['keys'][0],o['keys'][-1]) for o in st.layers],flush=True)
def checkbed():
 d=Scene([D/'terrain/layers.json'],origin=0,h=1080)
 views=[]
 for n,pic in frames([4714,4754,4762,4764,4789,4809]):
  bed=d.render(n)
  ground=material(n).broad(1)<1
  openmask=(Press(n,pic).mask<1)&ground
  d0=c.absdiff(pic,bed)
  residual=pic.astype('float32')-bed
  print(n,'MAE',round(np.mean(d0[openmask]),3),flush=True)
  rows=[]
  for y in range(0,560,70):
   sl=np.s_[y:y+70,:];v=openmask[sl]
   rows.append(np.median(residual[sl][v],axis=0).round(1).tolist())
  print('tint',rows,flush=True)
  if n in [4714,4754,4809]:
   f=material(n)
   q=fit(np.hstack([bed,f.inspect(Press(n,pic).clear(pic))]),.362)
   views.append(q)
 save(R/'Terrain.jpg',np.vstack(views))
if __name__=='__main__':terrain();checkbed()
