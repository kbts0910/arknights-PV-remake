"""Assemble the optical layers for review, fixing the exact exposure duplicates."""
from .drift import *
def lock(items):
 for ob in items:
  keys=ob['keys']
  a,b=keys[0][0],keys[-1][0]
  table={r[0]:r for r in keys}
  for frame in rests:
   n=int(frame)
   if a<=n-1<=b:
    q=state(keys,n-1)
    if n+1<=b:table[n+1]=[n+1,*state(keys,n+1)]
    table[n-1]=[n-1,*q];table[n]=[n,*q]
   elif a==n:
    if b>a:table[n+1]=[n+1,*state(keys,n+1)]
    del table[n]
  ob['keys']=[table[k] for k in sorted(table)]
 return [o for o in items if o['keys']]
def pack():
 s=Stack(D,1477,1715,0,(1920,1080))
 for path in ['focus/layers','light/layers','wind/layers','print','symbols','aperture']:
  s.layers.extend(json.loads((D/(path+'.json')).read_text())['layers'])
 s.layers=lock(s.layers)
 assert len(set(o['name'] for o in s.layers))==len(s.layers)
 s.dump()
 print(len(s.layers),'layers',flush=True)
def audit():
 from Studio.edit import image
 items=[]
 for n in range(1477,1716):
  im=image(n)
  ref=sample(n)
  x0,x1=132,948
  ab=c.absdiff(ref[x0:x1],im[x0:x1])
  dd=0 if n==1477 else c.absdiff(im,prev).mean()
  df=0 if n==1477 else c.absdiff(sample(n),sample(n-1)).mean()
  items.append([n,ab.mean(),np.mean(ab>35),df,dd])
  prev=im
  if n in rests:assert dd==0,(n,dd)
  if not n%16 or n in [1477,1530,1584,1585,1617,1643,1684,1693,1715]:print(n,round(ab.mean(),2),round(dd,2),flush=True)
  if n in [1477,1496,1527,1530,1555,1584,1585,1586,1592,1617,1644,1665,1681,1688,1696,1715]:save(R/f'final_{n}.jpg',im)
 np.savetxt(R/'final.csv',items,delimiter=',',fmt='%i,%.5f,%.6f,%.4f,%.4f')
 print('Average',np.mean(items,axis=0))
if __name__=='__main__':
 if 'test' not in sys.argv:pack()
 if 'pack' not in sys.argv:audit()
