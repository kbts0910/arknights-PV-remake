"""Read the host project, verify all key offsets, mute ranges and a sample render."""
from verify import *
def conform():
 sys.path.insert(0,str(S01))
 import composite
 cv.setNumThreads(1)
 s=readset('layers')
 install={ob['name']:ob for ob in composite.layers if str(ob['file']).replace('\\','/').startswith('breeze/ridge/')}
 assert len(install)==len(s.layers)
 for ob in s.layers:
  t=install[ob['name']]
  assert S01/t['file']==BASE/ob['file']
  assert t['z']==50.
  assert t['keys']==[[n,x,y+256,*rest] for n,x,y,*rest in ob['keys']]
 for n in [55,*FRAMES,217]:
  names={l['name']for l in composite.layers if state(l['keys'],n) is not None}
  for name,(first,last) in REMOVE.items():
   if first<=n<=last:assert name not in names
  if n in (55,217):assert not set(install)&names
  for l in ORIGINAL:
   if l['name'].startswith(('A02_Hilt_','A04_'))and state(l['keys'],n) is not None:
    assert l['name'] in names
 print('All',len(install),'installed. Mutes, key offsets, actor, hilt and continuity verified.',flush=True)
 for n in [56,65,75,81,96,106,108,109,112,131,172,177,190,216]:
  active=composite.roll(n)
  own=overlay(n,plate(n),s)
  err=cv.absdiff(active,own)
  print(n,'mean',np.round(err.mean(),6),'peak',err.max(),flush=True)
  assert err.mean()<.2
if __name__=='__main__':conform()
