"""Left is the complete source, right the complete independent render. No split wipe."""
from camera import *
sys.path.insert(0,str(PROJECT))
from S06.mural.player import render
from time import perf_counter
RANGES={
 'Hilt':[2147,2148,2152,2156,2167,2176,2184,2194,2199,2202,2203,2204],
 'Silk':[2205,2206,2208,2212,2216,2221,2233,2241,2254,2256,2257,2258],
 'Sight':[2259,2260,2261,2263,2265,2269,2275,2287,2299,2307,2312,2315],
 'Song':[2316,2317,2318,2322,2326,2334,2345,2360,2378,2392,2406,2412]}
def metrics(n,a,b,elapsed):
 sl=np.s_[132:948]
 # From 2394 onward the incoming feet and ink are added by S06/steps.
 # Ending frames are shown intact but are not included in the foreground score.
 d=cv.absdiff(a,b)
 ma=d[sl].mean() if n<=2393 else np.nan
 s=d[sl].astype(U)
 psnr=20.*np.log10(255./max(.05,np.mean(s*s)**.5)) if n<=2393 else np.nan
 u,v=[area(g[sl],(384,163)) for g in (a,b)]
 return [n,ma,psnr,cv.absdiff(u,v).mean() if n<=2393 else np.nan,d[:132].mean(),d[948:].mean(),elapsed]
def pair(name,a,b,n,w):
 return np.hstack([block(a,'Original    F'+str(n),w),block(b,'Mural    F'+str(n),w)])
def inspect(k):
 ns=RANGES[k];rows=[];tiles=[]
 for n,v in grab(ns):
  start=perf_counter()
  b=render(n)
  rows.append(metrics(n,v,b,perf_counter()-start))
  tiles.append(pair(k,v,b,n,620))
  if n in [2147,2148,2176,2204,2205,2233,2258,2259,2287,2315,2316,2317,2360,2392,2406]:
   dump('pair_'+str(n),pair(k,v,b,n,1920),96)
  if len(tiles)==4:
   dump(k+'_compare_'+str(n),np.vstack(tiles),93)
   tiles=[]
  print(n,np.round(rows[-1][1:],2),flush=True)
 np.savetxt(str(QA/(k+'_scores.csv')),rows,fmt='%.6f',delimiter=',',header='n,mae,psnr,mae_384,north,south,seconds')
if __name__=='__main__':
 for k in sys.argv[1:] or SHOTS:inspect(k)
