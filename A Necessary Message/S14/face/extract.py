"""Set the face and type in register. The press is visible in every date, so
initially estimate a neutral glyph matte from the least contaminated paper."""
from survey import *
from functools import lru_cache
W,H=1920,556
D=(W,H)
FRAME=np.s_[262:818,:]
BAND=np.s_[169:383,145:1788]
BBOX=(145,169,1643,214)
PRINT=np.float32([248.,249.,250.])
REF=5313
HOLDS=(5323,)
def end(n):return n+1 if n+1 in HOLDS else n
def seq(a=5300,b=5374):return [n for n in range(a,b+1) if n not in HOLDS]
def shots(ids):return ((n,f[FRAME].copy()) for n,f in grab(ids,False))
def small(q,size):return c.resize(q,size,interpolation=c.INTER_AREA)
def edge(n,f):
 return f[FRAME].copy()
def region():
  mask=np.zeros((H,W),np.float32)
  for x,y,r,b in [(162,180,274,329),(246,232,704,340),(345,232,471,366),(515,225,676,364),(674,186,802,330),(767,238,841,335),(820,201,932,332),(932,216,1058,335),(1366,223,1761,339),(1601,215,1684,373)]:
   mask[y:b,x:r]=1.
  return mask
def background(flag,weight,scheme=4):
  im=np.broadcast_to(flag[:,:,None],(*flag.shape,3)) if flag.ndim==2 else flag
  b=carry(im,weight)
  return b[:,:,0] if flag.ndim==2 else b
def neutral(pic):
  q=P(pic)
  lo=q.min(2)
  wk=region()
  v=unit((lo-207.)/38.)*wk
  return v
def lay_type(ref):
  # The midline of the script is neutral even over the amber iris.
  q=P(ref)
  wk=region()
  v=neutral(q)
  b=q[:,:,0]
  raw=smooth((b-209.)/34.)*wk
  fg=unit(spread(raw,3)*5.)*wk
  a=1.-fg
  shade=background(q,a)
  delta=np.clip(PRINT-shade,0.,253.)
  p=unit(((q-shade)*delta).sum(2)/np.maximum(364.,(delta*delta).sum(2)))
  p=np.maximum(v,p*fg)
  p*=wk
  k=np.uint8(p>.27)
  total,labels,stats,pts=c.connectedComponentsWithStats(k,8)
  keep=stats[:,4]>=36
  keep[0]=False
  mask=spread(P(keep[labels]),3)
  return unit(p*mask)
def master():
  ids=[5303,5305,5307,5309,5311,5313,5315,5317,5318,5320,5322,5324,5325,5328]
  examples=[]
  for n,m in shots(ids):
   examples.append(m)
  ref=examples[ids.index(REF)]
  median=np.partition(np.stack(examples),len(ids)//2,axis=0)[len(ids)//2].copy()
  # Prefer the alternate proof when a tiny island of blur covers one serif
  glyph=lay_type(median)
  g=lay_type(ref)
  gly=unit(.64*g+.36*np.maximum(glyph,g))
  save(M/'plate.png',ref)
  save(M/'litho.png',median)
  save(M/'firstprint.png',u8(gly*255.))
  line=np.vstack([ref[BAND],median[BAND],u8(np.stack([glyph[BAND]]*3,2)*255.),u8(np.stack([g[BAND]]*3,2)*255.)])
  save(F/'letters.jpg',line)
  x,y=coords(H,W)
  im=ref.copy()
  for i in range(0,W,100):
   c.line(im,(i,0),(i,H),(104,113,124),1,c.LINE_AA)
   for j in [25,282,522]:
    c.putText(im,str(i),(i+1,j),0,.48,(0,0,0),3,c.LINE_AA)
    c.putText(im,str(i),(i+1,j),0,.48,(211,221,241),1,c.LINE_AA)
  for j in range(0,H,50):
   c.line(im,(0,j),(W,j),(102,123,130),1,c.LINE_AA)
   for i in [2,857,1821]:
    c.putText(im,str(j),(i+1,j),0,.55,(0,0,0),3,c.LINE_AA)
    c.putText(im,str(j),(i+1,j),0,.55,(226,240,249),1,c.LINE_AA)
  save(F/'measure.jpg',im)
if __name__=='__main__':master()
