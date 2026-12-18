"""Optical-axis estimates and geometric anchors. Frame 5516 is the rest exposure."""
from meter import *
import functools,time
REF=5516
MEAS=R/'negatives.npy'
@functools.lru_cache(maxsize=1)
def negatives():
 if not MEAS.is_file():
  t=MEAS.with_suffix('.tmp')
  buf=np.lib.format.open_memmap(t,dtype='uint8',mode='w+',shape=(LAST-FIRST+1,816,1920,3))
  for n,a in frames(range(FIRST,LAST+1)):
   buf[n-FIRST]=a[132:948]
  buf.flush();del buf
  t.rename(MEAS)
 return np.load(MEAS,mmap_mode='r')
def shot(n):return negatives()[n-FIRST]
def take(n,rect=(0,132,1920,948)):
 x,t,r,b=rect
 return shot(n)[t-132:b-132,x:r]
def overview():
 src=shot(REF)
 for n in [5377,5389,5416,5440,5463,5486,5507,5516,5545,5574,5595]:
  q=shot(n)
  t=q.copy()
  for y in range(160,946,40):
   l=138 if y<520 else 84
   c.line(t,(0,y-132),(1919,y-132),(65,l,79),1)
   for x in range(0,1920,320):c.putText(t,str(y),(x+2,y-134),0,.35,(221,207,201),1,c.LINE_AA)
  for x in range(0,1920,40):
   c.line(t,(x,0),(x,816),(89,92,145),1)
   for y in range(180,946,160):c.putText(t,str(x),(x+1,y-132),0,.35,(223,219,192),1,c.LINE_AA)
  z=c.addWeighted(t,.49,q,.85,4)
  save(R/f'Canvas_{n}.jpg',q)
  save(R/f'Grid_{n}.jpg',z)
  if n in [5377,5516]:
   save(R/f'Twilight_{n}.jpg',u8((q.astype('float32')-13.)*2.1))
def trace():
 # Unique marks at the crowns, solitary branches, grave crosses and clumps of trees.
 centers=np.array([(460,505),(560,437),(708,563),(581,545),(617,607),(738,587),(859,598),(905,628),(990,596),
 (1050,585),(1193,644),(1260,658),(314,623),(550,653),(899,710),(780,756),(356,681),(520,717),
 (981,875),(977,821),(963,753),(981,693),(1005,632),(1022,610),(1406,738),(1380,757),(1837,572),
 (1730,718),(1810,642),(1679,712),(1490,685),(1494,597),(133,836),(249,833),(290,817),(336,838),(556,828),
 (694,858),(718,841),(748,846),(850,850),(1076,850),(1188,839),(1241,851),(1264,844),(1324,849),(1490,854),
 (1516,846),(1632,842),(1664,852),(1702,832),(1835,849),(1530,411),(1315,469),(432,293),(1279,409),(258,408),
 (790,523),(1048,481),(815,542),(395,576),(98,640),(111,598),(192,554),(428,506),(625,688),(1518,710),(1572,740),
 (727,625),(891,620),(1027,544),(1468,332),(1098,399),(1151,629),(1716,681),(1686,612),(1760,598),(1800,610),(1890,582),
 (56,544),(226,528),(336,540),(508,482),(763,594),(848,618),(906,611),(964,607),(1079,620),(1170,660),
 (370,695),(497,709),(668,727),(825,749),(867,713),(1364,761),(1389,758),(1416,759),(1444,755),(270,672),(1024,771),(971,732),
 (1066,840),(1153,894),(756,904),(431,894),(429,650),(479,654),(351,661),(703,677),(859,677),(903,684),
 (1600,680),(797,502),(565,464),(676,505),(639,526),(1167,536),(1300,550),(1387,517),(1402,395),(1676,353)])
 ref=contrast(shot(REF));measure=[]
 for n in sorted(set(list(range(5377,5600,8))+[5382,5495,5516,5554,5583,5594])):
  current=contrast(shot(n))
  det=[]
  for u,v in centers:
   v-=132
   # Coarse search, large enough for the first and last exposures.
   r=24 if v<640 else 17;d=31
   if u<r+d or u>=1920-r-d or v<r+d or v>=816-r-d:continue
   patch=ref[v-r:v+r+1,u-r:u+r+1]
   field=current[v-r-d:v+r+d+1,u-r-d:u+r+d+1]
   f=c.matchTemplate(field,patch,c.TM_CCORR_NORMED)
   _,peak,_,(i,j)=c.minMaxLoc(f)
   if min(i,j)<1 or max(i,j)>=2*d:continue
   def pos(row,x):
    lo,mid,hi=row[x-1:x+2]
    return x-d+.5*(hi-lo)/max(.0001,2*mid-lo-hi)
   a,b=pos(f[j],i),pos(f[:,i],j)
   det.append((n,u,v+132,a,b,peak,patch.std()))
  measure.extend(det)
  print(n,len(det),flush=True)
 np.savetxt(R/'measure.csv',measure,fmt='%.6f',delimiter=',')
if __name__=='__main__':
 q=negatives()
 if 'trace' not in sys.argv:overview()
 trace()
