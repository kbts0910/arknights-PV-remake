"""Isolate ink, letterforms and inscriptions before painting the stone beneath them."""
from textpath import *
from functools import lru_cache
@lru_cache(None)
def scorecard():
 return {int(n):row for n,row in json.loads((D/'typography.json').read_text()).items()}
def grow(m,p):
 return c.dilate(m,c.getStructuringElement(c.MORPH_ELLIPSE,(2*p+1,2*p+1)))
def paintline(board,pts,w=5):
 c.polylines(board,[np.int32(pts).reshape(-1,2)],False,255,w,c.LINE_AA)
@lru_cache(None)
def nib(name):
 a=read(D/'type'/(name+'.png'))
 if name=='SUN':
  # Hand separate the N from the ragged, solar ring it crosses.
  a[:,237:337]=0
  paintline(a,[237,27,267,26,342,233],15)
  paintline(a,[258,27,258,231,241,236,274,236],4)
  paintline(a,[342,26,342,230],5)
  paintline(a,[324,23,359,26],6)
 if name=='FOR':
  # Separate the curl advancing from the R toward WILL.
  a[58:98,318:334]=0
  a[104:178,359:376]=0
  a[170:204,419:]=0
 if name=='PEACE':a[233:,0:307]=0
 m=np.uint8(a>33)
 return grow(m,3),grow(m,8)
def pressfit(name,n,pic):
 if name=='CentreRing':
  b,g,r=c.split(pic)
  if n==4689:
   keep=(r>119)&(c.subtract(r,g)>49)&(c.absdiff(g,b)<64)
  else:
   keep=(b>83)&(r>98)&(g>94)&(c.absdiff(r,b)<61)&(c.absdiff(g,b)<30)
  return np.uint8(keep)
 if name=='Spur':
  if n<4764:return np.uint8(title(pic,True)>27)
  return np.uint8(title(pic)>57)
def filaments(n,pic,coords):
 h,w=pic.shape[:2]
 if 4689<=n<4714:
  x,y=1425,92
  if n<=4692:
   p=poly([(1448,457),(1513,340),(1630,263),(1819,113),(1920,99),(1920,314),
     (1740,324),(1638,438),(1599,545),(1660,699),(1850,672),(1920,695),(1920,1080),
     (1688,1080),(1490,819),(1437,662)],0,(h-y,w-x),(x,y))
  else:
   p=poly([(1450,412),(1565,324),(1656,200),(1800,103),(1920,100),(1920,307),
     (1720,301),(1598,471),(1622,631),(1769,719),(1920,674),(1920,1080),
     (1681,1080),(1566,881),(1428,748)],0,(h-y,w-x),(x,y))
  Y,X=np.ogrid[y:h,x:w]
  d=((X-1911)/444.)**2+((Y-553)/389.)**2
  band=((d>.38)&(d<1.47))|((Y>735)&(X>1670))
  glyph=grow(pressfit('CentreRing',n,pic[y:,x:])*np.uint8((p>.2)|band),4)
  yield 'Ring',206,x,y,glyph
 elif n>=4762:
  # Two alternating thin diagonals connect the R and the left stem of W.
  y=coords['WILL'][0]
  x=159
  hi=min(665,y+389)
  p=poly([(190,y+291),(398,y+84),(257,y+71),(339,y+23),(249,y-123),(272,y-182),
   (408,y-56),(572,y-270),(660,y-244),(465,y+6),(700,y-40),(694,y+30),(529,y+67),
   (641,y+224),(508,y+246),(412,y+196),(428,y+347),(338,y+333),(405,y+90),(194,y+350)],0,(hi,550),(x,0))
  Y,X=np.ogrid[:hi,x:x+550]
  slots=((X<416)&(Y<y+363))|((X<542)&(Y<y+199))
  slots|=((X<652)&(Y<y+75))|((X<499)&(Y<y+348))
  glyph=grow(pressfit('Spur',n,pic[:hi,x:x+550])*np.uint8((p>.2)|slots),3)
  yield 'Spur',209,x,0,glyph
def micro(n,coords):
 if n<4619:
  yield 'Verse',53,507,212,541
  yield 'EarthLine',49,544,431,576
  yield 'RiverLine',1488,544,1885,578
 elif n<=4688:
  for i,y in enumerate(coords['DYNASTIES']):
   yield 'Cycle'+str(i),338,y+184,691,y+215
 elif n<=4713:
  yield 'SunLine',1079,524,1420,559
 elif n>=4762:
  drift={4762:35,4763:15,4764:9,4765:5,4766:3}.get(n,0)
  yield 'Hold',589+drift,67,790+drift,106
  yield 'PeaceLine',589+drift,106,813+drift,142
def dynamic(name,src,red,a,b):
 # A broadening beyond the consensus shape is allowed only for optical blur.
 q=title(src,red)
 m=grow(np.uint8(q>(37 if red else 68)),2)
 return np.maximum(a,m*b)
class Press:
 def __init__(self,n,pic):
  self.n=n;self.parts=[]
  self.mask=np.zeros(pic.shape[:2],'uint8')
  coords=scorecard().get(n,{})
  if not coords:return
  H,W=self.mask.shape
  def add(name,z,x,y,m):
   if not np.any(m):return
   t=max(0,y);b=min(H,y+m.shape[0]);r=x+m.shape[1]
   if t>=b:return
   p=m[t-y:b-y]
   a=self.mask[t:b,x:r]
   p=p*(1-a)
   if not np.any(p):return
   a[p>0]=1
   i,j,k,v=bbox(p,1)
   self.parts.append((name,z,x+i,t+j,p[j:v,i:k]))
  for tag,x,y,r,b in micro(n,coords):
   if y>=H or b<=0:continue
   m=np.ones((b-y,r-x),'uint8')
   add(tag,236,x,y,m)
  for label,red in groups(n):
   x,r,h,ref,y0=TYPE[label]
   a,b=nib(label)
   for i,y in enumerate(coords[label]):
    t=max(y,0);v=min(y+h,H)
    if t>=v:continue
    valid=np.s_[t-y:v-y]
    m=dynamic(label,pic[t:v,x:r],red,a[valid],b[valid])
    tag=label.title()+str(i)
    if label=='DYNASTIES':
     j=int(np.clip(y+139-t,0,len(m)))
     if j:add(tag,225,x,t,m[:j])
     if j<len(m):add('Fall'+str(i),222,x,t+j,m[j:])
    else:add(tag,224 if label in ('WILL','COME') else 223,x,t,m)
  for row in filaments(n,pic,coords):add(*row)
 def clear(self,img,patch=None):
  if not self.parts:return img.copy()
  # At three radii, carry only pigment from the unlettered side of a stroke.
  # A registered support from adjacent poses may replace the widest fill.
  dest=img.copy()
  mask=self.mask
  for x,t,r,b in islands(self.n,mask):
   sl=np.s_[t:b,x:r]
   src=img[sl];m=mask[sl]
   if not np.any(m):continue
   seat=1.-m.astype('float32')
   if patch is not None:
    base,weight=patch
    src=src.copy()
    w=weight[sl]*m
    src[w>0]=base[sl][w>0]
    seat=seat+w
   wash=weighted(src,seat,3,(15.,6.,2.7,1.5))
   dest[sl][m>0]=wash[m>0]
   if patch is not None:
    good=(w>0)
    dest[sl][good]=u8(src[good]*w[good,None]+wash[good]*(1.-w[good,None]))
  return dest
 def print(self,st,end,src,base):
  for name,z,x,y,m in self.parts:
   sl=np.s_[y:y+len(m),x:x+m.shape[1]]
   tile=mattecut(src[sl],base[sl],m,threshold=2.8,allow=.014)
   if not np.any(tile[:,:,3]>5):continue
   stamp(st,'Ink'+name+'_'+str(self.n),tile,z,self.n,end,x,y)
def islands(n,mask):
 # The two columns of type move separately; the spaces between them stay open.
 edges=[0,820,1920] if n<4689 else [0,1920]
 if n>=4762:edges=[0,1100,1920]
 for l,r in zip(edges,edges[1:]):
  a,b,c0,d=bbox(mask[:,l:r],39)
  if a==c0:continue
  yield max(0,l+a-7),b,min(1920,l+c0+7),d
SAMPLE=[4521,4527,4569,4572,4578,4585,4595,4615,4619,4638,4642,4663,4677,4685,4686,4689,4690,4697,4713,4762,4764,4782,4809]
def specimens(ids=SAMPLE):
 for n,pic in frames(ids):
  p=Press(n,pic)
  clear=p.clear(pic)
  face=cover(pic,(21,19,17))
  for name,z,x,y,m in p.parts:
   sl=np.s_[y:y+len(m),x:x+m.shape[1]]
   over(face[sl],mattecut(pic[sl],clear[sl],m,threshold=2.8,allow=.014))
  save(R/('Paper%d.jpg'%n),fit(np.vstack([clear,face]),.47))
  print(n,len(p.parts),int(p.mask.sum()),flush=True)
if __name__=='__main__':specimens()
