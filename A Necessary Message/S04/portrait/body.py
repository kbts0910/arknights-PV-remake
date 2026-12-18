"""Isolate the drawing on connected planes. Shared focus, independently editable transforms."""
from pigments import *
def material():
 m=masks()
 for name,tag in [('sash','P04_Sash'),('blue','P05_BlueArc')]:
  m[tag]=(m[tag][0],load(name+'.png',0).astype(U)/255.)
 return load('clean.png'),m
@lru_cache(1)
def readings():
 raw=np.loadtxt(str(QA/'probes.csv'),delimiter=',')
 g={}
 for i,tag in enumerate(PROBES):
  q=raw[raw[:,1]==i]
  k=((q[:,2]>=4)&(q[:,5]<1.8)&(q[:,6]>.39))[:,None]
  num=k*q[:,3:5]
  z=cv.GaussianBlur(num,(1,13),2.18,sigmaY=2.18)
  den=cv.GaussianBlur(k.astype(U),(1,13),2.18,sigmaY=2.18)
  v=np.clip(z/np.maximum(.64,den),-.32,.32)
  v*=fade(q[:,0],1332,1342)[:,None]
  for n in HOLD:v[n-1327]=v[n-1328]
  g[tag]=v
 return g
LOCALES={'Horizon':'bird','Sash':'hem','BlueArc':'hem','FallingLock':'strandL',
 'LeftHorn':'hairL','RightHorn':'hairR','Mantle':'torsoR','Collar':'neck','Cravat':'jewel',
 'Cameo':'jewel','Hands':'hand','WindLeft':'hairL','WindRight':'hairR','Profile':'mouth',
 'Gaze':'eyes','Fringe':'fringe','Backlight':'loop'}
def figure(a,m):
 # Nearest unoccluded pigment under the nose, under the palm, and beneath each curl.
 # Retain the visible edge in both drawings for bilinear resampling during the pullback.
 hide=np.zeros((CH,CW),U)
 for tag,(z,alpha) in sorted(m.items(),key=lambda item:-item[1][0]):
  l,t,r,b=crop(alpha,pad=34);rc=np.s_[t:b,l:r]
  hole=((hide[rc]>.995)&(alpha[rc]>.002))
  hole=cv.erode(np.uint8(hole),None,iterations=2).astype(bool)
  pic=a[rc].copy()
  if np.any(hole):
   forbid=(alpha[rc]<.01)|hole
   rough=nearest(pic,forbid)
   # Visibility is decided by the masks, not by hue, including the dark hair against ink.
   patch=blur(rough,1.88)
   pic[hole]=patch[hole]
  image=paint(pic,alpha[rc])
  origin=(l+ORIGIN[0],t+ORIGIN[1])
  yield tag,z,image,origin
  hide+=alpha*(1.-hide)
def stock(a,m):
 cover=np.zeros((CH,CW),U)
 for z,v in m.values():cover+=v*(1.-cover)
 hole=cv.erode(np.uint8(cover>.995),None,iterations=3)
 edge=cv.distanceTransform(hole,cv.DIST_L2,5)
 stretch=nearest(a,hole>0)
 # Paint the cold left ground and the warm right paper underneath the character.
 rng=np.random.default_rng(241)
 cloud=dotfield(rng,PLANE,(93,76))*7.4+dotfield(rng,PLANE,21)*2.8+dotfield(rng,PLANE,4)*1.22
 def knots(left,right):
  return np.stack([np.interp(Y,[82,280,490,741,1065],v) for v in left],axis=2).astype(U)
 cold=knots([[133,171,179,165,121],[137,162,159,145,77],[151,163,153,127,46]],0)
 cream=knots([[201,202,219,211,193],[210,212,227,220,206],[227,226,238,232,216]],0)
 paper=cold+(cream-cold)*fade(X+cloud*5,505,1237)[:,:,None]
 paper+=cloud[:,:,None]
 hidden=blur(1.-np.exp(-edge*.053),1.35)
 under=u8(paper*hidden[:,:,None]+stretch*(1.-hidden[:,:,None]))
 a=a.copy();a[hole>0]=under[hole>0]
 return a
def eyes(plan,piece,z,origin,shift):
 # The first three exposures use local lid cels. Their ink already contains the shutter blur.
 for n,v in grab([1327,1328,1329]):
  reg=align(v,n)
  x,y=origin
  roi=reg[region(x,y,x+piece.shape[1],y+piece.shape[0])]
  k=.916 if n==1327 else .804 if n==1328 else .52
  sigma=FOCUS[n-1327][2]
  soft=blur(piece[:,:,:3],sigma)
  # Preserve the upper lash gradients beneath the defocus.
  col=k*roi+(1.-k)*soft
  mask=blur(piece[:,:,3],max(.4,sigma*.43)).astype(U)/255.
  tag='P16_Lids_%04d'%n
  asset=save(tag,paint(col,mask))
  plan.place(tag,asset,z,[anchored(n,origin)])
 camera(plan,'P16_Gaze',piece,z,origin,FOCUS[3:],shift=shift)
def backdrop(plan):
 # The two open planes overlap beneath the shoulder and extend beyond both matte bars.
 q=np.zeros((9,16,3),'uint8');q[:]=[15,13,12]
 ref=save('P00_Ground',q)
 plan.expose('P00_Ground',ref,1.,1327,1476,0,0,138.)
def assemble(plan):
 a,m=material()
 backdrop(plan)
 sky=stock(a,m)
 for tag,z,op in [('P01_ColdPaper',1.4,fade(X,1061,986)),('P02_IvoryPaper',1.6,fade(X,860,943))]:
  camera(plan,tag,paint(sky,op),z)
 for tag,z,piece,origin in figure(a,m):
  k=LOCALES[tag.split('_')[1]]
  def shift(n):return readings()[k][n-1327]
  if tag=='P16_Gaze':eyes(plan,piece,z,origin,shift)
  else:camera(plan,tag,piece,z,origin,shift=shift)
  print(tag,piece.shape[:2],flush=True)
if __name__=='__main__':
 p=Plan();assemble(p);p.finish('body')
