"""Shared screen origins for the white crown, navy counterprint and broad title."""
from lettering import *
@lru_cache(4)
def shifts(k):return np.loadtxt(str(QA/('print_'+k+'.csv')),delimiter=',')
def reg(k,n,label):
 table=shifts(k)
 j=[v[0] for v in DETAIL[k]].index(label)
 return table[n-int(table[0,0]),1+3*j:4+3*j]
def gap(k,n,label):
 n=n-1 if n in HOLD else n
 if k=='Song':
  if n>=2342:return 0.
  x,y,s=reg(k,n,'Tomorrow')
  x2,y2,s2=reg(k,n,'Song')
  y0=(y-y2)*.5
  if n<=2318:y0=y if label=='Tomorrow' else -y2
  return y0 if label=='Tomorrow' else -y0
 if k=='Sight':
  if label=='Line':
   if n<2264:return np.interp(n,[2259,2260,2261,2262,2263],[33.1,22.9,17.,14.,11.7])
   if n>2298:return reg(k,n,'Crown')[1]-1.
   return .55*reg(k,n,'Crown')[1]+.45*reg(k,n,'Line')[1]
  return reg(k,n,label)[1]
 raise ValueError((k,n,label))
RECT={'Crown':(0,128,1920,710),'Tomorrow':(0,0,1920,379),'Song':(427,590,1493,1080),'Border':(75,132,1845,948)}
KEYS={'Sight':[2259,2260,2261,2263,2264,2265,2268,2270,2272,2274,2277,2279,2282,2284,2287,2289,2291,2294,2296,2298,2301,2303,2306,2308,2310,2313,2315],
 'Song':[2316,2317,2318,2319,2321,2322,2324,2325,2328,2331,2335,2339,2343,2347,2351,2357,2360,2363,2367,2370,2374,2378,2381,2385,2389,2392]}
def direct(v):
 lo=np.minimum(np.minimum(v[:,:,0],v[:,:,1]),v[:,:,2])
 hi=np.maximum(np.maximum(v[:,:,0],v[:,:,1]),v[:,:,2])
 c=hi-lo
 return u8(255.*fade(lo.astype(U),182,238)*fade(c.astype(U),35.,6.))
def rim(v):
 b,g,r=[v[:,:,i].astype(U) for i in range(3)]
 d=abs(b-32.)+abs(g-27.)+abs(r-24.)
 return u8(255*fade(d,35.,5.))
def views(k,n,v,label):
 l,t,r,b=RECT[label];w,h=r-l,b-t
 a=direct(v) if label!='Border' else rim(v)
 yy=0. if label=='Border' else gap(k,n,label)
 g=warp(a,move(l,t+yy),(w,h),True)
 y=np.arange(t,b)+yy
 keep=(y>=135.)&(y<946.)
 if label=='Border':
  # Ignore the white words and the brightest part of the dive for this vote.
  if n in [2317,2318,2319,2321]:keep[:]=False
  topgap=gap(k,n,'Tomorrow')
  keep&=(y>=199.+topgap)
 return g,keep
def quantiles(samples,ks,level=.42):
 out=np.zeros_like(samples[0]);num=np.zeros_like(out)
 ks=np.asarray(ks)
 for start in range(0,out.shape[0],24):
  sl=np.s_[start:start+24]
  bank=np.asarray([q[sl] for q in samples]);mask=ks[:,sl,None]
  count=np.sum(mask,axis=0)
  sort=np.sort(np.where(mask,bank,255),axis=0)
  j=(np.maximum(0,count-1)*level).astype('int32')
  out[sl]=np.take_along_axis(sort,j[None],axis=0)[0]*(count>0)
  num[sl]=np.minimum(255,count)
 return out,num
def trace(k):
 labels=['Crown'] if k=='Sight' else ['Tomorrow','Song','Border']
 bank={key:[] for key in labels};ks={key:[] for key in labels}
 for n,v in grab(KEYS[k]):
  for label in labels:
   a,t=views(k,n,v,label)
   bank[label].append(a);ks[label].append(t)
 for label in labels:
  masks=bank[label];accepted=ks[label]
  med,votes=quantiles(masks,accepted,.48)
  hi,_=quantiles(masks,accepted,.8)
  lo,_=quantiles(masks,accepted,.20)
  put(QA/(label+'_coverage.png'),np.dstack([lo,med,hi]))
  dump(label+'_print',med)
  dump(label+'_screen',np.hstack([area(a,(706,round(706*a.shape[0]/a.shape[1]))) for a in (lo,hi)]))
  print(label,'ink',int((med>120).sum()),flush=True)
if __name__=='__main__':trace(sys.argv[1])

def mirrored(a):
 b=np.zeros_like(a);b[:,1:]=a[:,:0:-1]
 return b
def keep_components(a,threshold=.15,minimum=23):
 cnt,lab,rc,_=cv.connectedComponentsWithStats(np.uint8(a>threshold))
 allowed=rc[:,4]>=minimum;allowed[0]=False
 return blur(cv.dilate(U(allowed[lab]),None,iterations=2),1.14)
@lru_cache(8)
def support(label):
 lo,mid,hi=[q.astype(U)/255. for q in cv.split(load(label+'_coverage.png'))]
 l,t,r,b=RECT[label]
 x,y=np.meshgrid(np.arange(l,r,dtype=U),np.arange(t,b,dtype=U))
 if label=='Crown':
  # Both wings use the same print. The hair behind them differs.
  a=.67*mid+.22*hi+.11*lo
  both=np.minimum(a,mirrored(a))
  base=.58*both+.21*(a+mirrored(a))
  reliable=fade(blur(both,2.6),.012,.091)
  base*=reliable
  base*=np.maximum(fade(y,502,465),fade(abs(x-960),220.,273.))
  base*=fade(y,681,642)
  base*=fade(y,185,215)
  base*=fade(abs(x-960),829.,786.)
  return base*keep_components(base,.104,19)
 if label=='Tomorrow':
  base=.29*lo+.60*mid+.11*hi
  band=fade(y,56.,118.)*fade(y,347.,312.)
  band*=1.-fade(x,895.,1065.)*fade(x,1448.,1340.)*fade(y,137.,104.)
  base*=band
  return base*keep_components(base,.13,24)
 if label=='Song':
  base=(.69*mid+.10*lo+.21*hi)
  base*=fade(y,693.,738.)*fade(y,1032.,998.)*fade(x,535,562)*fade(x,1404,1346)
  return base*keep_components(base,.13,24)
 raise ValueError(label)
@lru_cache(8)
def envelope(label):
 p=support(label)
 a=(blur(p,1.04)>.14).astype('uint8')
 return cv.dilate(a,None,iterations=2)
def suppress(mask,stamp,l,t):
 h,w=stamp.shape[:2]
 x0=max(0,l);x1=min(1920,l+w);y0=max(0,t);y1=min(1080,t+h)
 if x1<=x0 or y1<=y0:return
 mask[y0:y1,x0:x1][stamp[y0-t:y1-t,x0-l:x1-l]>0]=0
def avoid(mask,k,n):
 labels=['Crown'] if k=='Sight' else ['Tomorrow','Song']
 for tag in labels:
  l,t,r,b=RECT[tag]
  suppress(mask,envelope(tag),l,int(round(t+gap(k,n,tag))))
 if k=='Sight':
  y=int(round(gap(k,n,'Line')+540))
  mask[y-18:y+18,634:1281]=0
  y=int(round(gap(k,n,'Blade')))
  mask[463+y:877+y,949:974]=0
  mask[745+y:836+y,916:1002]=0
 else:
  mask[341:384,652:1288]=0
  # The lettering is stationary after the first ten exposures, unlike the drawing.
  if n<=2320:
   mask[132:940]=0 if n>2316 else mask[132:940]
def plots():
 for label in ['Crown','Tomorrow','Song']:
  dump(label+'_guide',u8(support(label)*255))
