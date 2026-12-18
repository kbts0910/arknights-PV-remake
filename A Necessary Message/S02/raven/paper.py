"""Cold wash, pulped fibre, tide marks, folded edges. Only 23x13 colour cells per lighting cue."""
from paint import *
from lettering import dolly
LIGHT=[605,612,619,624,629,634,643,649,656,659,663,666,668,672,677,685,693,699,707,716,731,744,759,778,796,817,846]
def tone(n,im,type_mask):
 y=im[:,:,1].astype(U); mask=(y>140)&(y<248)
 t,b=bounds(n)
 mask[:t+5]=False;mask[b-6:]=False
 if n<642:mask[TOP+300:]=False
 if n<=615:mask&=(y>202)
 if n>=731:mask&=~((X>1638)&(Y>385))
 if n<=665:mask&=(y>191)
 if n>666:mask&=(y<243)
 if n>625:
  blank=np.zeros_like(y)
  blank[TOP:TOP+560]=cv.warpAffine(type_mask,dolly(n),(W,560))
  mask&=(cv.dilate(blank,np.ones((9,9),'uint8'))<.1)
 # Average only locally plausible paper samples. Remove ink, birds and glints.
 sz=(23,13)
 d=mask.astype(U)
 mean=lambda x:cv.resize(x,sz,interpolation=cv.INTER_AREA)
 grid=mean(im.astype(U)*d[:,:,None])/np.maximum(mean(d)[:,:,None],.00001)
 cov=mean(d)
 for i in range(9):
  kernel=np.ones((3,3),'float32')
  z=cv.filter2D(grid*cov[:,:,None],-1,kernel)/np.maximum(.000001,cv.filter2D(cov,-1,kernel))[:,:,None]
  weight=clip(cov/.53)[:,:,None]
  grid=grid*weight+(1-weight)*z
  cov=np.maximum(cov,cv.dilate(cov,kernel)*.75)
 grid=blur(grid,.64)
 return grid
def tonalplates():
 title=cv.imread(str(QA/'lettering.jpg'),0)/255.
 banks={}
 for n,im in wide([t for t in LIGHT if t<=744]):
  banks[n]=tone(n,im,title.astype('float32'))
 # Frame after the burn starts has no uncontaminated estimate in the lower-right quadrant.
 # Continue the underlying colour changes instead of sampling the burnt paper.
 banks[759]=banks[744]*.72+np.array([214.,211.,210.])*.28
 banks[778]=banks[744]*.48+np.array([219.,217.,216.])*.52
 banks[796]=banks[744]*.45+np.array([222.,219.,217.])*.55
 banks[817]=banks[796]*.76+np.array([205.,205.,205.])*.24
 banks[846]=banks[817]
 rng=np.random.default_rng(1236)
 out={}
 for n,z in banks.items():
  # Fine independent winter haze. Keep colour grains separate in the full size overlay.
  wh=(481,205)
  sky=up(z.astype('float32'),wh)
  cloud=field(rng,(15,10),wh)*.89+field(rng,7,wh)*.63+field(rng,2,wh)*.41
  edge=np.exp(-np.minimum(np.arange(481),np.arange(480,-1,-1))*.097)
  timing=np.interp(n,[605,619,626,649,660,689,708,742,770,846],[.59,.78,.92,.92,1.,1.,1.,.78,.61,.50])
  bias=np.interp(n,[605,621,636,648,659,666,679,690,705,748,770,846],[3.4,3.1,4.,4.4,4.7,4.65,3.35,3.15,2.8,2.7,2.6,2.6])
  bias+=np.interp(n,[605,612,619,624,629,634,643,649,656,659,663,666,668,672,677,685,699,716,731,744,759,778,796,817,846],[-1.,.08,2.4,3.2,3.9,2.75,2.1,1.75,.83,1.75,1.76,2.87,2.44,2.1,1.7,1.43,.94,1.49,1.86,1.90,1.,.25,.2,.1,.1])
  sky+=((cloud-6.*edge[None,:])*timing+bias)[:,:,None]
  out[n]=u8(sky)
 return out
def light(plan,plates):
 for i,n in enumerate(LIGHT):
  m=LIGHT[max(0,i-1)];e=LIGHT[min(len(LIGHT)-1,i+1)]
  file=write('light_%03d'%n,plates[n],False)
  if n==605:keys=[at(q,s=4) for q in spans(n,e)]
  else:
   start=m
   if 635<=n<=699 and n in (643,649,656,659,663,666,668,672,677,685,693,699):start=n-1
   keys=[at(start,s=4,a=0),at(n,s=4)]
   if e>n:keys.append(at(e,s=4))
  plan.place('R01_Wash_'+str(n),file,1+i*.01,keys)
def paper(plan):
 rng=np.random.default_rng(606)
 thin=field(rng,(2,1))
 fibres=field(rng,(14,1))
 pulp=.97*thin+.65*field(rng,4)+.61*fibres+.75*field(rng,1)
 # Use several blank swatches to recover the paper's high-frequency variance, rejecting the terrain.
 q=next(grab([605],True))[1].astype(U)
 chips=[]
 for i in range(0,400,100):
  for j in range(35,1635,320):
   patch=q[i:i+100,j:j+320].copy()
   patch=np.clip(patch-blur(patch,12),-22,22)
   chips.append(patch)
 rng.shuffle(chips)
 stamp=np.zeros((900,1920),'float32')
 for r in range(9):
  for col in range(6):
   u=chips[(r*6+col)%len(chips)]
   stamp[100*r:100*(r+1),320*col:320*(col+1)]=u
 # A cold half-tone stain. Registration changes as the paper settles.
 power=clip(.025+.017*pulp-.013*stamp[:H])
 skin=ink(power,(128,122,123),8.*thin)
 file=write('fibres',skin,False)
 plan.place('R02_Fibres',file,1.48,[at(n,x,y,1.016,a) for n,x,y,a in [(605,-21,-127,.82),(626,-17,-130,.9),(673,-11,-128,1),(709,-7,-125,1),(846,-3,-132,.94)]])
 # Broken charcoal flecks over the shoulders of the snow field.
 for k in range(4):
  mist=np.zeros((H,W),np.uint8)
  inkflow=field(rng,5)
  for i in range(2920):
   x,y=rng.integers(0,W),rng.integers(0,H)
   power=(min(1.,abs(x-960)/712))**2*(.26+.74*clip((640-y)/420))
   if rng.random()>power:continue
   angle=rng.normal(13,52)
   ln=max(3,int(abs(rng.normal(1,13))))
   wt=max(1,int(abs(rng.normal(1,3))))
   if x<33 or x>1887:ln*=2;angle=90+rng.normal(0,8)
   shade=round(rng.uniform(6,62))
   cv.ellipse(mist,(int(x),int(y)),(ln,wt),angle,0,311,shade,-1,cv.LINE_AA)
  a=mist.astype(U)/255*clip(.46+.35*field(rng,2)+.34*inkflow+.25*field(rng,1))
  matte=write('silts_%d'%k,ink(a,(120,108,100),13.*pulp))
  # Alternating dry strokes. Long wet pressure rather than sliding blocks.
  knots=[605,612,620,628,636,646,656,661,668,674,681,690,699,706,714,724,735,746,757,770,793,818,846]
  ks=[]
  for j,n in enumerate(knots):
   v=np.interp(n,[605,615,623,645,660,678,704,745,846],[0.,.04,.63,.39,.98,1.,.54,.15,.22])
   wt=[.7,.32,.01,.16][(j+k)%4]
   ks.append(at(n,a=v*wt))
  plan.place('R03_Silt_%02d'%k,matte,1.6+.01*k,ks)
 if True:
  deck=19*np.exp(-np.minimum(np.abs(X-4-.024*(Y-220)),np.abs(1911-X-.029*(Y-220)))/7.7)
  im=ink(clip(deck/120)*(1-.2*field(rng,9)),(82,80,78))
  film=write('paper_edge',im,False)
  plan.place('R03_Fold',film,1.8,[at(605,a=.69),at(640,a=.36),at(680,a=.21),at(846,a=.045)])
if __name__=='__main__':
 p=Plan();light(p,tonalplates());paper(p);p.finish('paper')