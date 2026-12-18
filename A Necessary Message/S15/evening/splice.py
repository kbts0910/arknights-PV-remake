"""Commit the individual stage books to the Studio timeline.

Optional manual overrides affect the combined manifest only. Individual
stage books and photography remain unchanged when adjusting the controls.
"""
from palette import *
from copy import deepcopy
PARTS=['iris','relief','marks','haze','orbs','glass','sun','ribbon','air','shutter']
def warp_cel(pic,profile,x,start,end):
 # Lift the trailing end relative to its original pin. Premultiply before
 # interpolation so a displaced gold glint does not acquire a black seam.
 pad=int(np.ceil(max(abs(np.array(profile)))))+3
 q=c.copyMakeBorder(pic,pad,pad,2,2,c.BORDER_CONSTANT)
 a=q[:,:,3:].astype('float32')/255.
 rgba=np.dstack([q[:,:,:3]*a,a])
 y,u=np.indices(a.shape[:2],dtype='float32')
 delta=np.interp(x+u-2,np.linspace(start,end,len(profile)),profile).astype('float32')
 if abs(delta).max()<.0001:return pic,0,0
 p=c.remap(rgba,u,y-delta,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
 return u8(np.dstack([p[:,:,:3]/np.maximum(.0001,p[:,:,3:]),p[:,:,3:]*255.])),2,pad
def options():
 q=json.loads((D/'controls.json').read_text(encoding='utf-8-sig'))
 move={int(n):np.float32(v) for n,v in q['ribbon_y'].items()}
 assert move and all(v.shape==(5,) for v in move.values())
 assert all(0.<=float(gain)<=1. for gain in q['brightness'].values())
 return q['brightness'],move
def alter(obj,part,gains,bends,wind):
 key=obj['name'].rsplit('_',1)[0]
 if part=='glass':key=key.removeprefix('Edge')
 # Crown is also a branch name. A reduced lens reflection should not
 # alter the tree.
 if part!='marks' and key in gains:
  for row in obj['keys']:row[4]=round(row[4]*float(gains[key]),6)
 if part=='ribbon':
  n,x,_,_,_,_=obj['keys'][0]
  profile=tween(bends,n)
  if max(abs(profile))<.0001:return
  x0,x1=wind[n][:2]
  new,left,above=warp_cel(read(ROOT/obj['file']),profile,x,x0,x1)
  dest=save(D/'ribbon_adjust'/(obj['name']+'.png'),new)
  obj['file']=dest.relative_to(ROOT).as_posix()
  for row in obj['keys']:row[1]-=left;row[2]-=above
def join(controls=None,save_book=True):
 st=stack(D)
 gains,bends=options() if controls is None else controls
 wind={int(row[0]):row[1:] for row in np.loadtxt(D/'wind.csv',delimiter=',')}
 covered=np.zeros(LAST-FIRST+1,'int32')
 report={}
 for name in PARTS:
  path=D/name/'layers.json'
  batch=json.loads(path.read_text(encoding='utf8'))['layers']
  report[name]=len(batch)
  assert batch
  for o in batch:
   alter(o,name,gains,bends,wind)
   assert (ROOT/o['file']).is_file(),o['file']
   assert str(o['file']).startswith('S15/evening/'),o['file']
   keys=o['keys'];times=[key[0] for key in keys]
   assert FIRST<=times[0]<=times[-1]<=LAST,(o['name'],times[0],times[-1])
   assert times==sorted(set(times))
   assert np.isfinite(np.asarray(keys)).all()
   assert all(0.<=k[4]<=1. for k in keys),o['name']
   covered[times[0]-FIRST:times[-1]-FIRST+1]+=1
  st.layers.extend(batch)
 assert (covered>0).all()
 st.layers.sort(key=lambda q:q['z'])
 if save_book:
  st.dump('layers.working.json')
  (D/'layers.working.json').replace(D/'layers.json')
 print(report,len(st.layers),'Exposure layers',covered.min(),covered.max(),flush=True)
 return st
if __name__=='__main__':
 join(save_book='dry' not in sys.argv)
