"""White type traced from independently registered moving masks.
Screen coordinates are independent of the underlying painting.
"""
from stencil import *
from evidence import base
from art import *
GATES={
 'Hilt':{
  'Rage':(232,284,490,1028),'Blade':(584,478,1068,610),
  'Battles':(1086,504,1351,583),'End':(1628,503,1920,581),
  'Meta':(118,605,306,936)},
 'Silk':{
  'Peace':(232,141,475,922),'Rage':(1743,162,1920,898),
  'Life':(-21,241,267,833),'Line':(661,499,1236,583),
  'Scratch':(1314,29,1818,810)},
 'Sight':{'Line':(607,499,1316,574),'Blade':(889,443,1028,886)},
 'Song':{'Line':(643,330,1279,393)}}
EVIDENCE={'Hilt':[2156,2158,2160,2162,2164,2168,2170,2172,2175,2176,2179,2182,2184,2188,2190,2192,2194,2196],
 'Silk':[2213,2215,2217,2220,2221,2223,2224,2226,2228,2230,2233,2236,2238,2240,2243,2245,2248,2250,2252,2254],
 'Sight':[2263,2264,2266,2268,2270,2273,2275,2277,2279,2282,2285,2287,2290,2292,2294,2299,2302,2305,2308,2311,2313,2315],
 'Song':[2332,2334,2336,2339,2340,2345,2348,2351,2354,2357,2360,2362,2366,2368,2372,2375,2378,2381,2384,2387,2390,2392]}
SPECIAL={'Hilt':[2147,2148,2150,2151,2152,2153,2154,2155,2195,2197,2199,2200,2201,2202,2203,2204],
 'Silk':[2205,2206,2207,2208,2209,2210,2211,2212,2214,2216,2255,2256,2257,2258],
 'Sight':[2259,2260,2261,2262],'Song':[2316]}
def offset(k,n,label):
 if n in HOLD:n-=1
 x,y,s=reg(k,n,label)
 if k=='Hilt':
  if n==2147 and label=='Rage':return -4.5,278.
  if n==2147 and label=='Meta':return -2.5,52.
  if label=='Meta':return reg(k,n,'Battles')[:2]
 if k=='Silk':
  if label=='Line' and n==2205:return -309.,2.
  if label=='Life':
   x=reg(k,n,'Peace')[0]*.966
   y=np.interp(n,[2205,2215,2233,2244,2256,2258],[1.7,1.2,0.,-.07,-.1,-.2])
  if label=='Scratch':return reg(k,n,'Line')[:2]*[.103,1.0] if n>2205 else (-22.,2.)
 if k=='Sight':return 0.,gap(k,n,label)
 if k=='Song' and label=='Line':return 0.,gap(k,n,'Tomorrow')*.33 if n<2324 else 0.
 return x,y
def alpha_ink(img,back):
 b,g,r=[img[:,:,i].astype(U) for i in range(3)]
 dark=np.minimum(np.minimum(b,g),r)
 chroma=np.maximum(np.maximum(b,g),r)-dark
 dm=fade(dark,182.,247.)*fade(chroma,41.,7.)
 under=gray(back).astype(U)
 lum=.15*b+.62*g+.23*r
 strength=clip((lum-under)/np.maximum(24.,249.-under))
 balance=fade(abs((r-b)-(1.-strength)*(back[:,:,2].astype(U)-back[:,:,0])),34.,12.)
 guard=fade(under,228.,148.)*balance
 projected=clip((strength-.034)*1.05)*fade(dark,49.,142.)
 return u8(255.*(dm*(1.-guard)+projected*guard))
def align(k,label,n,mask):
 l,t,r,b=GATES[k][label]
 x,y=offset(k,n,label)
 return warp(mask,move(l+x,t+y),(r-l,b-t),True)
def sample(k):
 buckets={label:[] for label in GATES[k]}
 art=load(k+'_clean.png')
 for n,v in grab(sorted(set(EVIDENCE[k]+SPECIAL[k]))):
  observed=base(k,n,art)
  a=alpha_ink(v,observed)
  a[:132]=0;a[948:]=0
  if n in EVIDENCE[k]:
   for label in buckets:buckets[label].append(align(k,label,n,a))
  if n in SPECIAL[k]:
   put(QA/('wet%d.png'%n),a)
   put(QA/('salt%d.png'%n),direct(v))
  if n%6==0:print(n,flush=True)
 for label,buf in buckets.items():
  a=np.sort(np.asarray(buf),axis=0)
  m=np.dstack([a[round(q*(len(buf)-1))] for q in (.23,.595,.816)])
  put(QA/(k+'_'+label+'_initial.png'),m)
  dump(k+'_'+label+'_sample',m[:,:,1])
if __name__=='__main__':sample(sys.argv[1])
