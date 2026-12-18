"""A grained sword and two coils of dry brushwork. Resolve a density map, then throw fresh dots."""
from paint import *
from lettering import dolly
def pressure(n,im,lg):
 y=im[:,:,1].astype(U)
 t,b=bounds(n)
 t=max(0,t+1)
 if b>812:b=816
 k=(y>60)&(y<243)
 k[:t]=False;k[b:]=False
 ink=cv.warpAffine(lg,dolly(n),(W,560))
 k[TOP:TOP+560]&=(cv.dilate(ink,None,iterations=2)<.12)
 # Estimate clean paper from a mesh of cells, k excludes the letterform.
 proxy=cv.resize(np.where(k,y,0).astype(U),(240,102),interpolation=cv.INTER_AREA)
 vn=cv.resize(k.astype(U),(240,102),interpolation=cv.INTER_AREA)
 q=proxy/np.maximum(vn,.00001)
 q[vn<.2]=0
 # Paper at the nearest outside edge. Close over the stroke and smooth.
 toe=np.ones((7,7),'uint8')
 q=cv.morphologyEx(q,cv.MORPH_CLOSE,toe)
 q=blur(cv.dilate(q,None),.95)
 paper=up(q)
 a=clip((paper-y-4)/np.maximum(paper-105.,35))
 # The late frames supply the very edge of the corners only.
 if n>=740:k[(X>1580)&(Y>320)]=False
 return a*k,k.astype(U)
def motif():
 lg=cv.imread(str(QA/'lettering.jpg'),0).astype(U)/255
 acc=np.zeros((H,W),U);cov=acc.copy()
 phases=[]
 for n,im in wide([681,686,690,694,702,705,708,711,714,717,720,723,726,729,732,735,738,740,742,744,746,748,750,752]):
  a,k=pressure(n,im,lg)
  wt=.32 if n<702 else .82 if n<=719 else 1
  acc+=wt*a;cov+=wt*k
  phases.append((n,up(blur(a,1.56),(640,272)),up(blur(k,1.56),(640,272))))
 p=blur(acc,.93)/np.maximum(blur(cov,.93),.23)
 # Restore symmetry under negative spaces (occlusion by the white design).
 flip=lambda a:cv.warpAffine(a,np.float32([[-1,0,1924],[0,1,0]]),WIDE)
 other=flip(p)
 root=961-(Y-280)*.016
 inside=(abs(X-root)<34)|((abs(X-root)<96)&(Y>409)&(Y<535))
 # The centre of the razor-thin sword is fully obscured for several rows.
 blade=p.copy()
 for y in range(220,558):
  r=np.arange(900,1013)
  miss=cov[y,r]<2
  if np.count_nonzero(miss):
   lo=196 if y<390 else 356;hi=339 if y<390 else 560
   seed=clip((y-lo)/(hi-lo))
   blade[y,r[miss]]=(1-seed)*p[lo,r[miss]]+seed*p[hi,r[miss]]
 filled=np.where(inside,blade,other)
 den=maskfade(cov,.3,4.4)
 p=p*den+filled*(1-den)
 p=np.where((X>1570)&(Y>317)&(cov<.8),other,p)
 # A blank central shield under the type, and outside the cut horns.
 gate=(np.abs(X-962)>30+207*maskfade(Y,75,203)*(1-maskfade(Y,313,439)))|inside
 gate&=((X>37)&(X<1887))
 gate&=~(inside&((Y<-64)|(Y>619)))
 # Remove paper grain from the density map. Grain is made again at full res for each exposure.
 p=clip((p-.059)*1.21)*gate
 p*=maskfade(blur(p,3.2),.019,.102)
 # Seal holes hidden under overlapping white ascenders before the writing appears.
 hole=((cov<=3)&(abs(X-962)>60)&(abs(X-962)<795)).astype('uint8')
 hole[:190]=0;hole[565:]=0
 patched=cv.inpaint(u8(255*p),hole,6,cv.INPAINT_TELEA).astype(U)/255.
 p=p*(1-.75*hole)+patched*.75*hole
 # Draw the blade edge in profile. Its waist bends two pixels to the left.
 win=np.arange(220,536)
 r=np.arange(924,997)
 xc=np.interp(win,[220,300,360,443,536],[962.5,961.0,960.4,962.5,963.1])
 wt=np.interp(win,[220,336,410,483,536],[13.15,12.85,12.75,15.7,15.3])
 core=np.clip((wt[:,None]+3.65-np.abs(r[None]-xc[:,None]))/8.1,0,1)
 core=core*.72+.072*np.exp(-((r[None]-xc[:,None])/6)**2)
 t=maskfade(win,220,235)*maskfade(win,536,513)
 p[220:536,924:997]=t[:,None]*core+(1-t[:,None])*p[220:536,924:997]
 p=u8(p*255).astype(U)/255
 dump('density.jpg',u8(255*p))
 return p,phases
# Exposure length changes from hand-painted holds to a field of rapidly drifting points.
CALLS=[(616,2),(618,2),(620,1),(621,1),(622,1),(623,1),(624,1),(625,1),(626,1),(627,1),
 (628,1),(629,1),(630,1),(631,1),(632,1),(633,1),(634,2),(636,1),(637,1),(638,1),(639,1),(640,1),(641,1),(642,1),(643,1),(644,1),(645,1),(646,1),
 (647,2),(649,2),(651,1),(652,2),(654,2),(656,3),(659,4),(663,3),(666,2),(668,4)]
# Preserve stochastic continuity while the stipple changes from a mist to
# a dense image. Between 642 and 670 the same dots often stay on the paper.
CALLS=[(n,k) for n,k in CALLS if n<=641]+[(n,2 if n==659 else 1) for n in range(642,672) if n!=660]
class Grain:
 def __init__(self):
  r=np.random.default_rng(91571)
  self.anchor=r.random((H,W),dtype=U)
  self.lock=r.random((H,W),dtype=U)<.49
  self.previous=None
 def take(self,rng,n):
  fresh=rng.random((H,W),dtype=U)
  if n<642:
   self.previous=fresh
   return fresh
  if n>=672:return np.where(self.lock,self.anchor,fresh)
  jump=np.interp(n,[642,643,648,650,652,654,657,662,666,671],[.42,.48,.33,.30,.15,.086,.11,.09,.098,.116])
  self.previous=np.where(rng.random((H,W),dtype=U)<jump,fresh,self.previous)
  return self.previous
def cue(n):
 return np.interp(n,[616,618,622,624,627,632,635,638,644,649,652,655,659,663,666,668,672,676,683,690,707,720,729,738,747,754,770,846],
  [.011,.028,.067,.092,.131,.204,.238,.254,.338,.467,.57,.642,.772,.854,.847,.867,.90,.951,.91,.838,.815,.87,.934,.946,.944,.966,.966,.966])
def grain(p,phases,n,rng,dots):
 # Guide the broad pressure changes on late impressions with coarse density votes.
 stage=np.interp(n,[616,624,638,650,661,668,672],[0,.16,.32,.65,.96,1,1])
 radius=float(np.interp(n,[616,624,638,648,657,663,672],[17,12,8,4.6,2.35,.9,1.1]))
 z=up(blur(up(p,(640,272)),radius/3)) if n<661 else p.copy()
 if n<661:
  z=.76*z+.24*p
  z=clip(z*float(np.interp(n,[616,624,637,648,657,661],[1.75,1.65,1.5,1.25,1.045,1.])))
 else:
  _,near,k=min(phases,key=lambda x:abs(x[0]-n))
  # Low bandwidth variation. Retain only fluctuations inside the stroke and its feather.
  delta=up(near)/np.maximum(.15,up(k))
  z=clip(z+.42*maskfade(up(k),.53,.93)*np.clip(delta-z,-.28,.28)*maskfade(blur(z,5),.02,.17))
 a1=np.interp(n,[618,644,659,672,710,735,781],[4.7,3.1,1.3,.87,1.22,.78,1.08])
 stroke=np.pi*(n-625)/42.
 def bend(phase):
  wind=np.sin(.011*X+.013*Y+stroke+phase)*.76 + np.cos(.004*X-.02*Y+2.1*stroke-phase)*.58
  brush=np.random.default_rng(731+int(phase*100)) if 641<=n<672 else rng
  return np.float32(a1*(wind+.45*field(brush,43)+.26*field(brush,10))+.41*field(brush,2))
 if n>=639:
  sharpen=float(np.interp(n,[639,656,671,694,718,746],[.05,.31,.54,.58,.54,.48]))
  z=clip(z+sharpen*(z-blur(z,4.4)))
 z=cv.remap(z,X+bend(0),Y+TOP+bend(1.37),cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 # Separate sparse grain from wet dark cores. Colour is neutral to keep the flicker in the paper.
 den=clip(z*cue(n))
 jitter=dots.take(rng,n)
 frac=clip((den-jitter)*11.+.5)*maskfade(den,0,.055)
 frac=blur(frac,.42)
 alpha=clip(frac*.955+den*.045)
 return alpha
def issue(i,p,phases,n,dots):
 rng=np.random.default_rng(371+i*157)
 a=grain(p,phases,n,rng,dots)
 # Corner turn of the upper and lower filigree intrudes 30px into the hilt rectangle.
 blade=(abs(X-962)<99)&(Y>-66)&(Y<625)
 blade&=((abs(X-962)<40)|((Y>409)&(Y<529)))
 blade&=(Y>-83)
 body=ink(a,(109,100,96))
 rim=body.copy();rim[blade,3]=0.
 body[~blade,3]=0.
 return write('filigree_%02d'%i,rim),write('sword_%02d'%i,body)
def type_on(plan):
 p,phases=motif()
 dots=Grain()
 def call(frames,n,m,idx):
  for j,k in enumerate(('Filigree','Sword')):
   plan.cel('R%02d_%s_%03d'%(6+j,k,n),frames[j],6+j,n,m)
 for i,(n,d) in enumerate(CALLS):
  frames=issue(i,p,phases,n,dots)
  call(frames,n,n+d-1,i)
  if i%10==0:print(n,flush=True)
 shots=[672,675,678,682,686,690,694,698,703,706,709,712,715,718,721,724,727,730,733,736,739,742,745,748,751]
 settled=[]
 for j,n in enumerate(shots):
  settled.append(issue(j+len(CALLS),p,phases,n,dots))
  if j%5==0:print(n,flush=True)
 hits=[684,709,733,757,782,806,831]
 n=672;k=0
 while n<=846:
  # Neighbouring dots move separately while the two paired ornaments stay anchored.
  t=round(np.interp(n,[672,752,794,846],[0,24,10,18]))
  if n<=752:
   j=int(np.clip(t+[0,2,-1,1,-2,0,1,-1][k%8],0,len(shots)-1))
  else:
   j=int(np.clip(t+[0,2,-1,4,-4,0,1,-3,3,-2][k%10],0,len(shots)-1))
  if k and prev==j:j=j+1 if j+1<len(shots) else j-1
  m=n+int(n+1 in hits)
  call(settled[j],n,m,j)
  k+=1;n=m+1;prev=j
if __name__=='__main__':
 q=Plan();type_on(q);q.finish('crest')
