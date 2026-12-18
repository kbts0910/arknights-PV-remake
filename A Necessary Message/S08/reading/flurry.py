"""Editable wind and snow. Fit transparent pigments to each moving particle."""
from gust import *
import warnings
CANDIDATES={
 0:[0,1,3,5,9,11,12,13,14,15,16,17,18,19,20,21,22,23,25,26,27,28,29,30,31,32,33,34,35,37,38,39,40,42,43,44,45,46,47,48,49,50,51,54,56,58,59,60,62,67,72,78,80,90,91,117,126],
 1:[1,2,3,4,5,6,7,8,10,11,12,13,14,15,16,19,20,21,22,25,28,31,34,40,51]}
NAMES={
 (0,0):'BokehEast',(0,1):'BokehFence',(0,3):'StoveFrost',(0,5):'CloudIce',
 (0,9):'EmberPair',(0,16):'DownSnow',(0,17):'HemGlint',
 (1,1):'WindGlare',(1,3):'WindShaft',(1,4):'WindTable',(1,6):'WindLow'}
def measured_pieces():
 for lane in (0,1):
  table=np.loadtxt(R/('Lane%d.csv'%lane),delimiter=',',skiprows=1)
  shape=read(R/('Lane%d.png'%lane))
  cnt,idx,stats,_=c.connectedComponentsWithStats(shape)
  for k in CANDIDATES[lane]:
   _,x,y,w,h,area,_=table[k]
   x,y,w,h=map(int,[x,y,w,h])
   j=np.where((stats[:,0]==x+ORIGIN[0])&(stats[:,1]==y+ORIGIN[1])&(stats[:,4]==area))[0]
   if not len(j):continue
   pad=(3,10)[lane]
   box=(x-pad,y-pad,w+2*pad,h+2*pad)
   l,t,r,b=box[0]+ORIGIN[0],box[1]+ORIGIN[1],box[2],box[3]
   q=np.uint8(idx[t:t+b,l:l+r]==j[0])
   if q.shape!=(b,r):continue
   mask=c.dilate(q,np.ones((1+pad,1+pad),'uint8'))
   yield lane,k,box,mask

def pieces():
 # Freeze the reviewed particle boundaries as editable outlines. A
 # connected-component index can change across OpenCV builds.
 for rec in json.loads((D/'snow_marks.json').read_text(encoding='utf8')):
  x,y,w,h=rec['rect']
  mask=np.zeros((h,w),'uint8')
  for p in rec['outline']:c.fillPoly(mask,[np.int32(p)],1)
  yield rec['depth'],rec['index'],rec['rect'],mask

def crop(a,x,y,w,h):
 return c.warpAffine(a,np.float32([[1,0,-x],[0,1,-y]]),(w,h),flags=c.INTER_CUBIC)

def pigment(pairs,mask,lane,k):
 # Estimate coverage from valid passes over different brush colours.
 # Reject partial occlusions, then solve the straight colour at each
 # sample with a weak bias towards pearl-white at very low opacity.
 refs=np.stack([t[0] for t in pairs]).astype('float32')
 bg=np.stack([t[1] for t in pairs]).astype('float32')
 valid=np.stack([t[2] for t in pairs])>234
 diff=refs-bg
 wb,ww,wr=(238.,236.,235.) if not lane else (246.,244.,242.)
 if not lane and k in [0,1]:wb,ww,wr=(247.,245.,239.)
 refcol=np.float32([wb,ww,wr])
 alpha=unit(diff[:,:,:,1]/np.maximum(31.,ww-bg[:,:,:,1]))
 alpha[~valid]=np.nan
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  a=np.nan_to_num(np.nanmedian(alpha,axis=0))
  a*=fade(a,.012,.058)*mask
  chroma=refcol+(diff-(refcol-bg)*alpha[:,:,:,None])/np.maximum(.11,alpha)[:,:,:,None]
  col=np.nanmedian(chroma,axis=0)
  trust=fade(a,.05,.48)[:,:,None]
  col=refcol+(np.nan_to_num(col)-refcol)*trust
  col=u8(np.clip(col,[172,178,174],[255,255,255]))
 if lane==0:
  # Compensate for two resampling steps on the sharp chalk tips.
  a=unit(1.39*a-.39*blur(a,1.04))
 else:
  a=unit(1.08*a-.08*blur(a,1.12))
 a[a<.012]=0
 return np.dstack((col,u8(a*255)))

def paint():
 st=stack(A)
 press=Press()
 p=Paper()
 cards=list(pieces())
 print(len(cards),'particle candidates',flush=True)
 cache=[[] for item in cards]
 ids=[3062,3064,3066,3067,3069,3073,3079,3086,3092,3100,3108,3115,3122,3130,3137,3144,3147,3154,3161,3168,3175,3182,3188,3194,3200,3207,3214,3220,3226,3232,3239,3244,3251,3258,3265,3273,3277,3280,3282]
 for n,b in frames(ids):
  raw=p.base(n)
  good=255-press.covered(n)
  good[:,:800][gate(n)>0]=0
  for i,(lane,k,(x,y,w,h),mask) in enumerate(cards):
   dx,dy=move(n,lane)
   xx=x+dx;yy=y+dy
   if xx+w<=0 or yy+h<=0 or xx>1919 or yy>815:continue
   v=crop(good,xx,yy,w,h)
   if not np.count_nonzero(v):continue
   cache[i].append((crop(b,xx,yy,w,h),crop(raw,xx,yy,w,h),v))
  if n%4==0:print(n,flush=True)
 for (lane,k,(x,y,w,h),mask),items in zip(cards,cache):
  if not items:continue
  rgba=pigment(items,mask,lane,k)
  if rgba[:,:,3].max()<16:continue
  l,t,r,b=bbox(rgba[:,:,3],1)
  keys=[]
  for n in range(FIRST,LAST+1):
   dx,dy=move(n,lane)
   if x+r+dx<0 or x+l+dx>1920 or y+b+dy<0 or y+t+dy>816:continue
   keys.append([n,x+l+dx,132+y+t+dy,1.,1.,0.])
  if not keys:continue
  name=NAMES.get((lane,k),('Ice' if lane==0 else 'Gust')+('%02d'%k))
  st.track(name,rgba[t:b,l:r],167 if lane==0 else 177,keys)
 st.dump()
 print('Snow assets',len(st.layers),flush=True)
if __name__=='__main__':paint()
