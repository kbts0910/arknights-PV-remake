"""Deliver a 1920 x 1080 shot with a 1920 x 816 lit area.
The previous picture continues behind this transparent drawing through 2415."""
from .study import *
from Studio.layers import draw,textures,state
import copy
def borders():
 s=Stack(D/'gate',2394,2481,0,(1920,1080))
 ns=[2394,2401,2403,2405,2407,2409,2411,2413,2415,2416,2418,2420,2423,2428,2431,2435,2440,2445,2450,2454,2459,2463,2467,2472,2477,2481]
 # Measure only the low-frequency spill in the unexposed margins.
 # Rebuild it as two coarse gradients. No picture area in either sample.
 for i,(n,src) in enumerate(grab(ns,False)):
  for j,(y,v) in enumerate([(0,src[:132]),(948,src[948:])]):
   k=c.resize(v,(44,22),interpolation=c.INTER_AREA).astype('float32')
   k=c.GaussianBlur(k,(5,3),.72,sigmaY=.4)
   a=c.resize(u8(k),(1920,132),interpolation=c.INTER_CUBIC)
   a[131 if j==0 else 0]=u8(a[131 if j==0 else 0]*.93)
   start=ns[max(0,i-1)];end=ns[min(len(ns)-1,i+1)]
   frames=[k for k in range(start,end+1) if k in [n,start,end] or (k in (2416,2417,2441,2442,2465,2466))]
   def weight(k):return min(1.,(step(k)-step(start))/max(1,step(n)-step(start))) if i else 1.
   s.track(('North_' if not j else 'South_')+str(n),a,400.+i*.0001,[[k,0,y,1.,weight(k),0.] for k in frames])
 s.dump()
def join():
 parts=[]
 for sub in ['ice','thorns','water','wash','damp','hem','sleet','gate']:
  raw=json.loads((D/sub/'layers.json').read_text(encoding='utf-8-sig'))['layers']
  for o in raw:
   if sub in ('ice','thorns','water'):
    keys=o['keys']
    if keys[-1][0]<2419:continue
    if keys[0][0]<2419:
     o=copy.deepcopy(o)
     o['keys']=[[2419,*state(keys,2419)]]+[k for k in keys if k[0]>2419]
   o['pass']=sub
   parts.append(o)
 parts.sort(key=lambda a:a['z'])
 (D/'layers.json').write_text(json.dumps(dict(layers=parts),ensure_ascii=False),encoding='utf8')
 print('Exposure tracks:',len(parts),flush=True)
 return parts
@functools.lru_cache(1)
def stack():return Scene([D/'layers.json'],origin=0,h=1080)
def paint(n,base=None):
 if base is None:base=np.zeros((1080,1920,3),'uint8')
 for o,p in stack().byframe[n]:
  if p[3]>.0001:draw(base,textures.get(o['file']),p,0)
 return base
def view(n):
 return paint(n)[132:948]
def proof():
 # Check the solo steps. Transition inspection is in Studio.edit with the live mural.
 seg=[2416,2418,2419,2420,2422,2423,2424,2425,2426,2427,2430,2433,2436,2439,2441,2443,2444,2446,2448,2452,2455,2458,2461,2463,2467,2469,2470,2471,2473,2475,2478,2481]
 pict=[]
 for i,n in enumerate(seg):
  a=view(n);q=sample(n);h=c.absdiff(q,a)
  print(n,round(h.mean(),2),'left',round(h[:,:551].mean(),2),'centre',round(h[:,600:1270].mean(),2),flush=True)
  if n in [2418,2422,2424,2427,2433,2444,2448,2463,2467,2470,2473,2478]:
   save(Q/f'project_{n}.jpg',np.hstack((q[:,576:1304],a[:,576:1304])))
  tile=fit(np.hstack((q[:,583:1329],a[:,583:1329])),.30)
  c.putText(tile,str(n),(9,226),0,.54,(245,251,253),1,c.LINE_AA)
  pict.append(tile)
  if len(pict)==8:
   save(Q/f'check_{i//8}.jpg',np.vstack([np.hstack(pict[j:j+2]) for j in range(0,8,2)]))
   pict=[]
 for f in [2417,2442,2466]:
  d=c.absdiff(view(f-1),view(f))
  print('Hold',f,d.mean(),d.max(),flush=True)
if __name__=='__main__':
 if 'gate' in sys.argv:borders()
 join()
 if 'check' in sys.argv:proof()
