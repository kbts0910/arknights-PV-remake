"""Optional check of the parent project's S01/inserts.py after integration."""
from verify import *
def conform():
 sys.path.insert(0,str(S01))
 import composite,inserts
 cv.setNumThreads(1)
 s=readset('layers')
 blender={x['name']:x for x in inserts.for_blender() if x['name'].startswith('B09_')}
 assert len(blender)==len(s.layers)
 for l in s.layers:
  b=blender[l['name']]
  assert S01/b['file']==BASE/l['file']
  for x,y in zip(l['keys'],b['keys']):
   assert x[2]+256==y[2]
   assert x[:2]+x[3:]==y[:2]+y[3:]
 expected={t['name'] for t in s.layers}
 def named(n):return {l['name'] for l in composite.layers if state(l['keys'],n) is not None}
 for n in [315,*FRAMES,352]:
  names=named(n)
  for name,(first,last) in REMOVE.items():
   if first<=n<=last:assert name not in names
  if n==315:assert 'Dry_Brush_315_33' in names
  if n==352:assert 'B03_Ribbon_18' in names
 print('All retained and muted intervals verified. Checked',len(blender),'3D layout entries.')
 for n in [316,321,327,331,333,334,343,346,349,351]:
  active=composite.roll(n)
  own=overlay(n,render(n),s)
  err=cv.absdiff(active,own)
  print(n,'mean',np.round(err.mean(),6),'peak',err.max(),flush=True)
  assert err.mean()<.2
if __name__=='__main__':conform()
