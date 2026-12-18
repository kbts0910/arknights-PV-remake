"""Fortifications, turrets, the two railings and the watch lights."""
from stage import *
RAILS=[
 [603,584,612,548,722,533,752,558,749,573],
 [1398,478,1401,432,1491,421,1512,428,1516,462]]
# Upper x, lower x at y=1090. The seams converge past the parapet.
COLUMNS=[
 ('WestTower',294,175),('WestWing',502,406),('WestLight',627,544),
 ('NearTower',838,792),('ShutGate',1068,1066),('Flank',1309,1364),
 ('Spire',1671,1776)]
LAMPS=[
 (70,732),(265,712),(438,765),(630,748),(837,729),(847,801),(834,646),
 (891,548),(1062,629),(1062,711),(1084,642),(1086,720),(1310,687),(1334,698),
 (1728,556),(276,736),(1712,537)]
def fort():
 return D/'rampart'
def watchlights(rig,n,pic,prior):
 # Dilate just past the copper halo, then recover the low wall below it.
 windows=np.zeros(pic.shape[:2],'uint8')
 for x,y in rig.project(LAMPS,n,2):
  c.circle(windows,(round(x),round(y)),16,255,-1)
 v=pic[:,:,2]
 ink=(v>58)&(prior>.45)&(windows>0)
 spots=c.dilate(ink.astype('uint8'),c.getStructuringElement(c.MORPH_ELLIPSE,(11,11)))
 spots*=c.erode((prior>.48).astype('uint8'),np.ones((7,7),'uint8'))
 dim=c.inpaint(pic,spots,4,c.INPAINT_TELEA)
 return dim,spots

def wallpaint(rig,n,pic,sky):
 # The wall is behind neither hand. Extend the skirt below the roofline
 # before compositing the masonry, keeping the watch lights separate.
 prior=rig.curb(n)
 support=blur(c.dilate(prior,np.ones((22,22),'uint8')),2.)
 body=c.erode(prior,np.ones((17,17),'uint8'))
 dim,spots=watchlights(rig,n,pic,prior)
 recto=rig.project([950,519,1205,465,1277,495,1290,565,951,600],n,2)
 overcoat=poly(recto,3.)*c.dilate(rig.bronze(n),np.ones((5,5),'uint8'))
 r=dim[:,:,2].astype('float32')
 horizon=sky[:,:,2].astype('float32')
 # All high-contrast battlements take their actual soft edge from the
 # darkness against the sky. Near the legs, rely on the roofline instead.
 ink=unit((horizon-r)/np.maximum(18.,horizon-42.))
 a=np.maximum(body,ink*fade(horizon-r,11.,31.)*support)
 # The approaching gauntlet belongs to the sculpture until the roof
 # really occludes it. Avoid carrying the knuckles on the masonry.
 d=rig.project([891,446,965,457,970,530,937,542,885,524],n)
 hand=poly(d,2.)*c.dilate(rig.bronze(n),np.ones((9,9),'uint8'))
 overcoat=np.maximum(overcoat,hand)
 # Do not multiply a second anti-aliasing ramp into the battlement.
 a=np.maximum(a,body)
 a=a*(1-overcoat)+np.maximum(body,blur(prior,1.25))*overcoat
 colour=cut(a,dim,sky)
 kk=u8(a*255)
 direct=overcoat>.08
 colour[direct,:3]=dim[direct]
 colour[kk==0,:3]=0
 return colour,dim,spots

def metal(st,rig,n,end,pic,sky,wallpainted):
 for title,pts in zip(['WestBars','EastBars'],RAILS):
  v=rig.project(pts,n,2)
  x,y=np.maximum(0,np.floor(v.min(0)-5).astype(int))
  r,b=np.minimum([1920,816],np.ceil(v.max(0)+5).astype(int))
  gate=poly(v,1.7,(b-y,r-x),(x,y))
  src=pic[y:b,x:r];bg=sky[y:b,x:r].copy()
  overlap(bg,wallpainted[y:b,x:r],0,0)
  gate*=fade(bg[:,:,1].astype('float32')-src[:,:,1],2.,8.)
  bars=mattecut(src,bg,gate,4.,.014)
  stamp(st,'Wall'+title+'_'+str(n),bars,89,n,end,x,y)
def lamps(st,n,end,pic,dim,spots):
 # Separate the two groups across the copper gate to localise their glow.
 for title,x0,x1 in [('West',0,960),('Gate',960,1410),('East',1410,1920)]:
  box=spots[:,x0:x1]
  l,t,r,b=bbox(box,1)
  if r<=l or b<=t:continue
  l+=x0;r+=x0
  rgba=mattecut(pic[t:b,l:r],dim[t:b,l:r],spots[t:b,l:r],5.,.015)
  stamp(st,'Wall'+title+'Lamp_'+str(n),rgba,92,n,end,l,t)
def prepare(subset=None):
 st=stack(fort(),*extent(1))
 rig=Rig(1)
 skies=Scene([place(1,'ceiling')/'layers.json'])
 for n,end,pic in shots(rig,2,subset):
  sky=skies.render(n)
  paint,dim,spots=wallpaint(rig,n,pic,sky)
  metal(st,rig,n,end,pic,sky,paint)
  lamps(st,n,end,pic,dim,spots)
  block=Cuts(st,n,end,paint,'Wall')
  x0,x1=-280,-260
  for i,(name,x,y) in enumerate(COLUMNS):
   start=x+(x-y)*.54
   v=[x0-24,227,start,227,x,543,y,1090,x1-24,1090]
   block.cut(name,84-i,rig.project(v,n,2),1.25)
   x0,x1=start,y
  block.cut('EastKeep',73)
  if n%8==0:print('wall',n,len(st.layers),flush=True)
 st.dump()
 return st
def review(subset=(4018,4033,4044,4067,4080)):
 sc=Scene([place(1,'ceiling')/'layers.json',fort()/'layers.json'])
 rig=Rig(1);boards=[]
 for n,src in frames(subset):
  pic=sc.render(n)
  bad=c.absdiff(pic,src)
  valid=rig.curb(n)>.01
  print(n,'BGR MAE',np.round(bad[valid].mean(0),2),'R errors',np.round(np.percentile(bad[valid][:,2],[95,99.7,99.97]),1),flush=True)
  valid=c.dilate(valid.astype('uint8'),np.ones((7,7),'uint8'))==1
  bad[~valid]=0
  boards.append(fit(np.hstack([pic[242:],u8(4.*bad[242:])]),.38))
 save(R/'Walls.jpg',np.vstack(boards))
if __name__=='__main__':
 prepare()
 review()
