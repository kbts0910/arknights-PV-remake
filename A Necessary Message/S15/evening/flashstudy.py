"""Proof sheets, visibly enlarged for trajectory work."""
from flight import *
def studies():
 dates=[5405,5414,5424,5436,5444,5458,5464,5471,5484,5491,5510,5516,5535,5543,5559,5575,5590,5600]
 tiles=[];birds=[]
 for n in dates:
  back=paper('strip',n)
  front=take(n,STRIP)
  v=3 if n<5580 else 7
  diff=front.astype('float32')-back.astype('float32')
  diff[max(1,aperture(n)[1]-STRIP[1]-2):]=0.
  t=u8(np.hstack([front.astype('float32')*1.42,back.astype('float32')*1.42,diff*v+113.]))
  t=fit(t[31:126],1.85)
  c.putText(t,str(n),(6,21),0,.55,(231,235,238),1,c.LINE_AA)
  tiles.append(t)
  if len(tiles)==6:
   save(R/('LoopStudy'+str(n)+'.jpg'),np.vstack(tiles));tiles=[]
  if n not in [5405,5436,5471,5516,5559,5590]:continue
  back=paper('air',n)
  front=take(n,AIR)
  diff=front.astype('float32')-back.astype('float32')
  t=u8(np.vstack([front,back,diff*2.6+138.])[:,198:703])
  q=np.vstack([a[86:247] for a in np.vsplit(t,3)])
  q=fit(q,2.45)
  c.putText(q,str(n),(6,21),0,.55,(229,236,241),1,c.LINE_AA)
  save(R/('Skylark'+str(n)+'.jpg'),q)
  print(n,flush=True)
if __name__=='__main__':studies()
