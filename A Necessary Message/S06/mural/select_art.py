"""Select unoccluded paint by exposure and reject overprinted type."""
from camera import *
VIEWS={
 'Hilt':[2147,2148,2150,2151,2153,2155,2158,2161,2164,2167,2170,2172,2175,2176,2178,2181,2184,2187,2191,2194,2196,2197,2199,2200,2201,2202,2203,2204],
 'Silk':[2205,2206,2207,2208,2209,2211,2213,2215,2218,2220,2223,2225,2228,2230,2233,2235,2239,2242,2244,2246,2248,2249,2250,2251,2252,2253,2254,2255,2256,2257],
 'Sight':[2260,2261,2262,2263,2264,2265,2267,2269,2272,2275,2278,2281,2284,2287,2289,2292,2294,2297,2300,2303,2306,2308,2310,2311,2312,2313,2314,2315],
 'Song':[2316,2317,2318,2319,2321,2323,2325,2328,2332,2336,2341,2345,2350,2355,2360,2365,2370,2375,2380,2384,2388,2390,2392,2394,2397,2400,2401,2402,2403]}
@lru_cache(12)
def zones(k,t,wh):
 w,h=wh
 z=np.zeros((h,w),np.uint8)
 def mark(l,u,r,b,value=1):
  cv.rectangle(z,(int(l*w/1920),int(u*h/1080)),(int(r*w/1920),int(b*h/1080)),value,-1)
 if k=='Hilt':
  mark(191,170,539 if not t else 970,950)
  mark(99,514,1904,574);mark(104,607,448,947)
 elif k=='Silk':
  mark(30,138,495,930);mark(53,484,1315,595);mark(1439,132,1919,930)
 elif k=='Sight':
  mark(132,158,1774,686);mark(886,268,1042,925)
 elif k=='Song':
  mark(0,125,1919,351 if not t else 461)
  mark(616,318,1320,413);mark(450,666 if not t else 516,1482,949)
  mark(147,259,599,519,3);mark(1289,232,1830,503,3)
  mark(545,200,710,886,3);mark(1202,193,1341,895,3)
 return z
def openmatte(n,v):
 k=shot(n)
 h,w=v.shape[:2];r=w/1920.
 t=(k=='Song' and n<2327) or (k=='Hilt' and n>=2203)
 z=zones(k,t,(w,h))
 blue=v[:,:,0];g=v[:,:,1];red=v[:,:,2]
 low=np.minimum(red,np.minimum(blue,g))
 high=np.maximum(red,np.maximum(blue,g))
 white=((low>239)|((low>212)&((high-low)<12)))&(z>0)
 if k in ('Hilt','Silk'):
  white|=(z>0)&(low>191)&((high-low)<10)
 if k=='Sight':white|=(z>0)&(low>190)&((high-low)<13)
 if k=='Song':
  # Dark counterprint is tracked as a separate frame around the face.
  upper=(blue>g)&(blue>red)&(high<63)
  white|=(z==3)&upper&(blue>17)&(red<37)
  if n>=2394:
   # Exclude all artwork belonging to the next shot.
   white[int(130*r):int(949*r),int(515*r):int(1105*r)]=True
   if n>=2402:white[int(760*r):int(949*r),:]=True
  if n in [2317,2318,2319,2320,2321,2322]:
   white|=low>227
 if n in [2257,2258,2259,2260,2261]:
  white|=(z>0)&(low>169)&((high-low)<18)
 invalid=cv.dilate(white.astype('uint8'),None,iterations=1 if w<1500 else 2)
 valid=255-invalid*255
 valid[:int(134*r)]=0;valid[int(946*r):]=0
 valid[:,:1]=0;valid[:,-1:]=0
 return valid
def nearest(a,hole):
 missing=hole.astype(np.uint8)
 if not missing.any():return a.copy()
 _,labels=cv.distanceTransformWithLabels(missing,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
 choices=a[missing==0]
 v=a.copy();v[hole]=choices[labels[hole]-1]
 return v
def vote(k,seq,flags,scale,sharp=False):
 h,w=seq[0].shape[:2]
 pane=np.zeros_like(seq[0]);votes=np.zeros((h,w),np.uint8)
 starts=VIEWS[k]
 for yy in range(0,h,28):
  sl=np.s_[yy:yy+28]
  band=np.array([x[sl] for x in seq])
  keep=np.array([x[sl]>154 for x in flags])
  g=band[:,:,:,1]
  counts=keep.sum(axis=0)
  votes[sl]=counts
  cutoff=.50 if k=='Song' else .394
  color=np.sort(np.where(keep,g,255),axis=0)
  idx=(np.maximum(0,counts-1)*cutoff).astype('int32')
  mid=np.take_along_axis(color,idx[None],axis=0)[0]
  delta=g.astype(U)-mid
  tolerance=8. if sharp else 16.
  valid=keep*clip(1.-(delta/tolerance)**2)
  # Give priority to consistent sharp samples in a neighbourhood of the anchor.
  if sharp:
   prefer=np.exp(np.array([-abs(n-ref(k))*.06 for n in starts],U))[:,None,None]
   valid*=.56+prefer
  norm=np.maximum(.001,valid.sum(axis=0))
  for c in range(3):pane[sl][:,:,c]=u8((band[:,:,:,c]*valid).sum(axis=0)/norm)
 return pane,votes
def trial(k):
 w,h=extent(k);shape=(w//2,h//2)
 stack=[];flags=[]
 for n,v in grab(VIEWS[k]):
  med=area(v,(960,540));alpha=openmatte(n,med)
  m=chain(sr(.5,-.25,-.25),local(n),move(*origin(k)),sr(2.,.5,.5))
  stack.append(warp(med,m,shape,True))
  flags.append(warp(alpha,m,shape,True))
 a,counts=vote(k,stack,flags,.5)
 region=counts<1
 q=nearest(a,region)
 put(QA/(k+'_rough.png'),q);put(QA/(k+'_valid.png'),counts)
 print(k,'initial',int((counts>0).sum()),'open areas',int(region.sum()),flush=True)
 dump(k+'_rough',q);dump(k+'_votes',u8(255.*(1.-np.exp(-counts.astype(U)*.23))))
if __name__=='__main__':
 for k in sys.argv[1:] or SHOTS:trial(k)
