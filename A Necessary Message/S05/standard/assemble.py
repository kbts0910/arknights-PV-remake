"""Validate the active atlas then publish the coordinated camera stacks."""
from Studio.source import *
from Studio.layers import Scene
import json,sys,re
from motion import BEGIN,END,D,R
from collections import Counter
HEAD=['illumination','inscription']
TAIL=['spear/spear','wind/atmosphere','type/vow/words','linen/flag']
def merged(names):
 all_items=[]
 for name in names:all_items+=json.loads((D/(name+'.json')).read_text('utf8'))['layers']
 return all_items
def dump(rows,start,stop,name):
 spec=dict(layers=rows,first=start,last=stop,canvas=[1920,1080],top=0)
 out=D/(name+'.json')
 out.write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8')
def audit(rows,first=BEGIN,last=END):
 assert len({p['name'] for p in rows})==len(rows),Counter(p['name'] for p in rows).most_common(5)
 files=set()
 for o in rows:
  k=np.array(o['keys'])
  assert k.ndim==2 and k.shape[1]==6 and np.all(np.diff(k[:,0])>0),o['name']
  assert np.all(np.isfinite(k)) and np.all(k[:,3]>0.) and np.all(k[:,4]>=0.) and np.all(k[:,4]<=1.),o['name']
  assert first<=k[0,0]<=k[-1,0]<=last,o['name']
  p=ROOT/o['file']
  assert p.is_relative_to(D) and p.is_file(),p
  files.add(p)
 sc=Scene([dict(layers=rows)],origin=0,h=1080)
 assert list(sorted(sc.byframe))==list(range(first,last+1))
 for n,items in sc.byframe.items():
  def count(name):return sum(o['name'].startswith(name) for o,_ in items)
  assert count('MidnightPage')==1,n
  if n<=1813:
   assert count('NorthHalo')==count('SouthHalo')==count('CallOut')==1
   assert count('AllInk')==int(n>=1727) and count('EvilInk')==int(n>=1745)
  elif n<=1820:assert all(q['name'] in ('MidnightPage','FadePaper') for q,_ in items),n
  else:
   assert count('Breath')==1,n
   assert count('Vow')==sum(n>=k for k in [1821,1826,1831,1840,1848,1857,1863]),n
   if n>=1823:assert count('Spear')==count('PyreRing')==1,n
   if n>=1827:assert count('StandardRed')==1,n
   if n>=1853:assert count('StandardGold')==1,n
 print(last-first+1,'frames',len(rows),'tracks',len(files),'unique images',round(sum(f.stat().st_size for f in files)/2**20,2),'MiB',flush=True)
def standard():
 ground=[p for p in merged(HEAD) if p['name']=='MidnightPage'][0]
 ground['keys'][0][0]=1821
 tail=[ground,*merged(TAIL)]
 audit(tail,1821,END)
 dump(tail,1821,END,'standard')
def assemble():
 sheets=merged(HEAD+TAIL)
 # The dark paper drops one code value as the pale ring becomes ivory.
 path=save(D/'CinderPage.png',np.full((16,24,3),7,np.uint8)).relative_to(ROOT).as_posix()
 sheets.append(dict(name='CinderPage',file=path,z=-15,keys=[[n,0,-256,88,1,0] for n in [1851,1860]]))
 # Group the exposure variants with their sharp drawings in the Blender file.
 for p in sheets:
  label=p['name']
  label=re.sub(r'^(.*?)(Lens|Grade)([0-9]{4})$',r'\1_\2\3',label)
  if '_' not in label:label=re.sub(r'^(.*?)([0-9]{4})$',r'\1_\2',label)
  if label.startswith('Vow'):label='Vow_'+label[3:]
  if label.startswith('CallOut'):label='CallOut_'+label[7:]
  p['name']=label
 audit(sheets)
 dump(sheets,BEGIN,END,'layers')
if __name__=='__main__':
 if '--standard' in sys.argv:standard()
 elif '--check' in sys.argv:audit(merged(['layers']))
 else:assemble()
