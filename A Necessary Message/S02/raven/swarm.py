"""Distant ravens on held cels. Estimate the moving birds relative to a temporal pigment model."""
from cut import *
from paper import LIGHT
from functools import lru_cache
# The flock has a separate exposure sheet. Double-exposures in the film at 660 and 684
# don't introduce extra poses.
BEATS=[652,656,659,663,666,668,672,674,677,681,685,688,690,693,697,699,702,706,710,
       713,715,718,722,724,727,731,735,738,740,743,747,749,752,755,758,760]
samples=[643,647,649]+BEATS+[763,765]
size=W//2,H//2
def small(im):return cv.resize(im,size,interpolation=cv.INTER_AREA)
@lru_cache(32)
def sky(n):
 a=max(t for t in LIGHT if t<=n)
 b=min(t for t in LIGHT if t>n)
 def shade(m):
  return cv.resize(cv.imread(str(ART/('light_%03d.png'%m)))[:,:,1],size,interpolation=cv.INTER_LINEAR).astype(U)
 if 643<=b<=699:return shade(a)-2
 return (shade(a)*(b-n)+shade(b)*(n-a))/(b-a)-2
def envelope():
 q=[]
 for n,im in wide(samples):
  y=small(im[:,:,1]).astype(U)
  paper=sky(n)
  v=(paper-y)/np.maximum(42,paper-96)
  # Fill the white spaces from opposite exposures with valid pigment.
  v=np.maximum(v,.004)
  v[y>248]=.004
  t,b=bounds(n)
  v[:(t+5)//2]=0;v[(b-4)//2:]=0
  q.append(blur(v,.83))
 return np.stack(q)
def target(n,im,bank,density):
 i=samples.index(n)
 near=np.median(bank[i-3:i+4],axis=0)
 arm=blur(density,1.6)
 p=sky(n)
 bg=p-(p-99.)*(.77*near+.23*arm)
 # Locate dark centres at 1/2 scale. The gate on the bisymmetric ornament
 # is stricter because those black particles change their position too.
 rgb=small(im).astype(U)
 y=rgb[:,:,1]
 t,b=bounds(n)
 t=max(0,(t+4)//2);b=min(H//2,(b-3)//2)
 red=blur(rgb[:,:,2]-y,1.25)
 y=blur(y,.84)
 valid=np.ones_like(y,dtype='uint8')
 valid[:t]=0;valid[b:]=0
 if n>=738:
  # Reject all soot and woodfire from the independent burning sheet.
  valid[314:,805:]=0
 a=bg-y
 m=blur(a,1.81)
 hard=maskfade(blur(arm,2.4),.025,.24)
 hit=((a>34.+37*hard)&(m>21.+21*hard))|((y<74.)&(m>13))|((a>26)&(red>6.))
 hit&=(valid>0)
 allfi=cv.dilate(hit.astype('uint8'),cv.getStructuringElement(cv.MORPH_ELLIPSE,(9,9)))
 count,labels,stat,_=cv.connectedComponentsWithStats(allfi)
 items=[]
 for idx in np.argsort(stat[:,4])[::-1]:
  if idx==0:continue
  x,z,w,h,area=stat[idx]
  if area<73:continue
  roi=np.s_[z:z+h,x:x+w]
  u=(labels[roi]==idx)&hit[roi]
  v=y[roi][u]
  if len(v)<7:continue
  d=a[roi][u]
  peak=d.max()
  spread=d.mean()
  grey=v.min()
  plaster=hard[roi][u].mean()
  if len(v)<20 and peak<49:continue
  if plaster>.65 and grey>78 and red[roi][u].mean()<3.7:continue
  if n>=700 and len(v)<19 and grey>115:continue
  if n>=747 and grey>118 and len(v)<48:continue
  if len(v)<34 and grey>143:continue
  items.append((int(idx),int(x),int(z),int(w),int(h),len(v),int(peak),int(grey)))
 return items,labels,bg
def detect(n,im,items):
 smallim=small(im)
 for j,(idx,x,y,w,h,s,peak,grey) in enumerate(items):
  cv.rectangle(smallim,(x,y),(x+w,y+h),(8,106,226),1)
  cv.putText(smallim,str(j),(x+1,y-1),0,.38,(12,34,216),1,cv.LINE_AA)
 cv.putText(smallim,str(n),(2,30),0,.66,(21,121,230),1,cv.LINE_AA)
 return smallim
def showhits():
 bank=envelope();density=small(cv.imread(str(QA/'density.jpg'),0)).astype(U)/255.
 buf=[]
 record={}
 for n,im in wide(BEATS):
  items,labels,bg=target(n,im,bank,density)
  print(n,len(items),sum(it[5] for it in items),flush=True)
  record[n]=items
  buf.append(detect(n,im,items))
  if len(buf)>=4 or n==BEATS[-1]:
   dump('candidates_%03d.jpg'%n,np.vstack(buf))
   buf=[]
 (QA/'candidates.json').write_text(json.dumps(record,indent=1),encoding='utf8')

def lift(im,n,item,labels,bg):
 idx,x,y,w,h,area,pk,g=item
 # Isolate a single connected, moving impression. Bridge narrow white cuts left by the
 # title, but forbid neighbouring impressions from entering the same matte.
 l=max(0,x-9);t=max(0,y-9);r=min(size[0],x+w+9);b=min(size[1],y+h+9)
 rr=np.s_[t:b,l:r]
 dim=((r-l)*2,(b-t)*2)
 owned=(labels[rr]==idx).astype(U)
 inside=(labels[rr]==0)|(labels[rr]==idx)
 edge=blur(cv.dilate(owned,None,iterations=1),2.2)*(inside+.13)
 support=clip(up(edge,dim))
 stripe=clearbars(im[2*t:2*b,2*l:2*r],n,2*t-TOP)
 sky0=up(bg[rr],dim)
 tone=up(sky(n)[rr],dim)
 y0=stripe[:,:,1].astype(U)
 # Reject the oscillating black stipple beneath these smaller birds.
 soot=maskfade(tone-sky0,5.,47.)
 v=blur(sky0-y0,1.15)
 hold=maskfade(v,4+soot*6,27+soot*21)
 hard=maskfade(blur(y0,1.2),112.,63.)
 support*=clip(.035+.96*hold+.33*hard)
 base=np.dstack((sky0+2.5,sky0,sky0-1.2))
 inked=unmix(stripe,base,support,lo=5.7,hi=46.)
 return inked,2*l,2*t-TOP
def distant(p):
 # Hand-record the flight to the right. In the source its last three gestures are printed
 # over the first burn stain, so these are pen marks on neutral paper instead of lifted pixels.
 poses=[
 (731,734,1893,400,1.0,14), (735,737,1759,478,.85,-21),
 (738,739,1787,506,.91,-12), (740,742,1807,525,1.06,16),
 (743,746,1815,532,1.,-6), (747,748,1834,544,.91,11),
 (749,751,1851,535,.7,-12), (752,754,1852,533,.77,8),
 (755,757,1856,537,.75,-9), (758,761,1871,528,.77,-27),
 (762,765,1907,521,.59,3)]
 drawings=[
 [[(7,19),(27,17),(38,14)],[(34,15),(37,26),(45,34)]],
 [[(4,24),(20,22),(33,14)],[(31,15),(34,24),(42,36)]],
 [[(4,16),(23,18),(36,20)],[(34,19),(38,29),(43,39)]],
 [[(5,23),(18,23),(30,20)],[(30,19),(34,30),(39,41)]]]
 for i,lines in enumerate(drawings):
  z=np.zeros((52,52),U)
  for stroke in lines:
   pts=np.int32(stroke)
   cv.polylines(z,[pts],False,.68,1,cv.LINE_AA)
   cv.line(z,pts[1],pts[2],.69,2,cv.LINE_AA)
  cv.ellipse(z,tuple(lines[1][0]),(3,2),23,0,360,.74,-1)
  a=blur(z,.76)
  r=write('last_wing_%02d'%i,ink(a,(118,108,105)))
  for j,(n,m,x,y,s,d) in enumerate(poses):
   if j%4!=i:continue
   offset=cv.getRotationMatrix2D((0.,0.),d,s)[:,:2]@np.float32([29,18])
   p.place('R14_LastWing_%03d'%n,r,14.3,[at(k,x-offset[0],y-offset[1],s,.83,d) for k in spans(n,m)])
 # Loose pigment flakes hitting the bottom margin of the aperture.
 flecks=[(735,737,1731,488),(740,742,613,561),(743,746,568,559),(747,748,562,553),(749,751,561,551)]
 for j,(n,m,x,y) in enumerate(flecks):
  z=np.zeros((54,58),U)
  rng=np.random.default_rng(112+j)
  for k in range(9):
   a,b=np.int32(rng.normal((28,27),(5.7,3.3)))
   cv.line(z,(a,b),(int(a+rng.normal(7,5)),int(b+rng.normal(3,3))),.43,1)
  r=write('fleck_%03d'%n,ink(blur(z,.95),(76,68,62)))
  p.cel('R14_Fleck_%03d'%n,r,14.4,n,m,.86,x-28,y-27)
def swarm(p):
 bank=envelope();density=small(cv.imread(str(QA/'density.jpg'),0)).astype(U)/255.
 for n,im in wide([n for n in BEATS if n<=735]):
  items,labels,bg=target(n,im,bank,density)
  m=BEATS[BEATS.index(n)+1]-1
  for j,item in enumerate(items):
   im0,x,y=lift(im,n,item,labels,bg)
   if np.count_nonzero(im0[:,:,3]>20)<12:continue
   ref=write('crow_%03d_%02d'%(n,j),im0)
   z=15+float(np.interp(item[5],[0,120,620,1700,3000],[0,.55,1.73,3.1,5.2]))
   p.cel('R15_Crow_%03d_%02d'%(n,j),ref,z,n,m,x=x,y=y)
 distant(p)
if __name__=='__main__':
 import sys
 if '--detect' in sys.argv:showhits()
 else:
  q=Plan();swarm(q);q.finish('swarm')
