from lens import *
KNS={'Hilt':[2147,2148,2150,2152,2156,2175,2196,2202,2203,2204],
'Silk':[2205,2206,2208,2212,2220,2233,2245,2255,2257,2258],
'Sight':[2259,2260,2261,2264,2275,2287,2300,2312,2314,2315],
'Song':[2316,2317,2319,2324,2333,2350,2378,2392,2402,2407]}
def white(v):
 low=np.min(v,axis=2)
 high=np.max(v,axis=2)
 return u8(255*fade(low.astype(U),190,250)*fade((high-low).astype(U),24,3))
def black(v):
 b,g,r=[U(v[:,:,i]) for i in range(3)]
 e=abs(b-42.)+abs(g-29.)+abs(r-27.)
 return u8(255*fade(e,51.,11.))
def sample():
 keys=sum(KNS.values(),[])
 arr={k:[] for k in KNS};ink=[]
 for n,v in grab(keys):
  k=shot(n)
  q=white(v)
  arr[k].append(block(q[132:948],n,513))
  if k=='Song':
   a=black(v)
   ink.append(block(a[132:948],n,513))
 arr['Ink']=ink
 for name,samples in arr.items():
  dump(name+'_type',np.vstack([np.hstack(samples[i:i+2]) for i in range(0,len(samples),2)]))
if __name__=='__main__':sample()
