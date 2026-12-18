"""Survey native candidate strokes against v8 without the replaced marks."""
from survey import *
from Studio.layers import state
from functools import lru_cache
POSES=[316,319,321,324,327,331,334,337,340,343,346,349]
DUR=dict(zip(POSES,[n-1 for n in POSES[1:]]+[351]))
# The 116 active drawing records in v8/full.json are identical to the
# original scene.json once the full-scene paper light is excluded.
V8=S01/'v8'/'full.json'
def records():
 p=V8 if V8.exists() else S01/'scene.json'
 layers=json.loads(p.read_text(encoding='utf8'))['layers']
 return sorted([l for l in layers if l['name']!='D04_Paper_light' and l['keys'][0][0]<=351 and l['keys'][-1][0]>=316],key=lambda l:l['z'])
ORIGINAL=records()
REMOVE={l['name']:[max(316,l['keys'][0][0]),min(351,l['keys'][-1][0])] for l in ORIGINAL
 if (l['name'].startswith('B03_Ribbon_') or l['name']=='Dry_Brush_315_33')
 and l['keys'][0][0]<=351 and l['keys'][-1][0]>=316}
@lru_cache(38)
def load(f):
 v=cv.imread(str(S01/f),-1)
 assert v is not None,f
 return v
def render(n,suppress=True):
 im=np.zeros((560,1920,3),'uint8')
 for l in ORIGINAL:
  name=l['name'];ks=l['keys']
  if ks[0][0]>n or ks[-1][0]<n:continue
  if suppress and name in REMOVE and REMOVE[name][0]<=n<=REMOVE[name][1]:continue
  k=state(ks,n);k[1]-=256.
  if k[3]<.0001:continue
  draw(im,load(l['file']),k,256)
 return im
def slice0(r):
 a,b,c,d=r
 return np.s_[b:d,a:c]
def field(r):
 a,b,c,d=r
 return np.meshgrid(np.arange(a,c,dtype=U),np.arange(b,d,dtype=U))
AREAS={
 'ribbon':(120,134,538,308),
 'left':(0,40,186,560),
 'arc':(765,280,1305,560),
 'east':(1290,0,1920,560),
 'cloud':(600,0,1130,259)}
def tiles():
 keep={k:[] for k in AREAS}
 for n,src in grab(POSES):
  base=render(n)
  for tag,rect in AREAS.items():
   if tag=='left' and n not in (316,321,324,327,331,337,340,343,346,349):continue
   if tag=='arc' and n not in (319,321,331,334,346,349):continue
   if tag=='east' and n not in (319,321,324,343,346,349):continue
   if tag=='cloud' and n not in (319,321,331,343,346,349):continue
   a,b,c,d=rect
   row=np.hstack([p[slice0(rect)] for p in (src,base)])
   cv.putText(row,str(n),(10,24),0,.47,(71,97,186),1,cv.LINE_AA)
   keep[tag].append(row)
   if len(keep[tag])=={'ribbon':6,'east':2,'arc':3,'left':5,'cloud':3}[tag]:
    rows=keep[tag]
    if tag=='left':
     rows=[np.hstack(rows[j:j+2]) for j in [0,2]]+[np.hstack([rows[4],np.zeros_like(rows[4])])]
    jpeg(tag+str(n),np.vstack(rows));keep[tag]=[]
  print(n,flush=True)
if __name__=='__main__':tiles()
