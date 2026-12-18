"""Assemble scene, aperture and annotated inspection sets."""
from palette import *
from Studio.layers import state,floats
import hashlib
PARTS=['meadow','turn','plains','halo','weather','distant','border']
def load(path):return json.loads(path.read_text(encoding='utf8'))['layers']

def locked(keys):
 # Copy the complete previous pose on repeated exposures, including camera
 # transforms and dim edge light. Insert adjacent samples to leave the rest
 # of the piecewise linear motion unchanged.
 table={k[0]:k for k in keys}
 lo=keys[0][0];hi=keys[-1][0]
 for n in HOLDS:
  if n<lo or n>hi:continue
  assert n>lo,('New object during held exposure',n)
  for t in range(n-1,min(n+1,hi)+1):
   table[t]=floats([t,*state(keys,hold(t))])
 return [table[t] for t in sorted(table)]

def assemble():
 st=stack()
 for folder in PARTS:
  for raw in load(D/folder/'layers.json'):
   raw['keys']=locked(raw['keys'])
   st.layers.append(raw)
 st.layers.sort(key=lambda v:v['z'])
 allparts=st.layers
 st.dump()
 st.layers=[v for v in allparts if v['z']<=259]
 assert len(st.layers)>0
 st.dump('scenery.json')
 st.layers=[v for v in allparts if v['z']>=420]
 st.dump('aperture.json')
 return allparts

def validate():
 ls=load(D/'layers.json')
 scn=load(D/'scenery.json')
 aperture=load(D/'aperture.json')
 assert ls==scn+aperture
 assert min(z['z'] for z in aperture)==420 and max(z['z'] for z in aperture)==423
 assert max(z['z'] for z in scn)<=259
 assert len({o['name'] for o in ls})==len(ls)
 files=set()
 for o in ls:
  assert o['file'].startswith('S07/hood/')
  p=ROOT/o['file']
  assert p.is_file() and p.stat().st_size>64,p
  files.add(p)
  rows=np.array(o['keys'])
  assert rows.shape[1]==6 and NEAR<=rows[0,0]<=rows[-1,0]<=LAST
  assert np.all(np.diff(rows[:,0])>0) and np.all(np.isfinite(rows))
  assert np.all((rows[:,3]>0)&(rows[:,4]>=0)&(rows[:,4]<=1.))
 total=sum(p.stat().st_size for p in files)
 scene=Scene([D/'layers.json'],origin=0,h=1080)
 assert len(scene.byframe)==LAST-NEAR+1
 print('TRACKS',len(ls),'ARTWORK',len(files),'MiB',round(total/1024**2,3),
       'Z',max(v['z'] for v in scn),min(v['z'] for v in aperture),max(v['z'] for v in aperture))
 for n in HOLDS:
  a={o['file']:k for o,k in scene.byframe[n-1]}
  b={o['file']:k for o,k in scene.byframe[n]}
  assert a==b,(n,set(a)^set(b),[k for k in a.keys()&b.keys() if a[k]!=b[k]])
  print('LOCK',n-1,n,len(a))
 for n in [NEAR,2598,2599,2625,2682,2685,2686,LAST]:
  full=scene.render(n)
  digest=hashlib.sha256(full.tobytes()).hexdigest()
  if n==2685:previous=digest
  if n==2686:assert previous==digest
  print('SHA256',n,digest,flush=True)
 return ls

def paired(n,b,f,scale=.39):
 x=fit(b,scale)
 y=fit(f,scale)
 for out,tag in [(x,'REFERENCE'),(y,'S07 / HOOD')]:
  c.putText(out,'%04d     %.2fs     %s'%(n,n/25.,tag),(15,29),0,.59,(205,204,196),1,c.LINE_AA)
 return np.hstack([x,y])

def detail(name):
 if name=='Wind':
  return [2482,2493,2504,2520,2533,2555,2569],np.s_[244:650,488:1368],.72
 if name=='Glance':
  return [2574,2578,2581,2585,2589,2593,2598],np.s_[350:695,626:1326],.83
 if name=='Drift':
  return [2482,2501,2502,2523,2524,2557,2558,2586],np.s_[512:948,1338:1920],.84

PAGES={'Back':[2482,2496,2524,2547,2568],
       'Turn':[2572,2577,2581,2586,2593],
       'Focus':[2595,2598,2599,2601,2606],
       'March':[2611,2625,2643,2667,2682]}

def review():
 scene=Scene([D/'layers.json'],origin=0,h=1080)
 prev_ref=prev_img=None
 rows=[]
 tiles={k:[] for k in [*PAGES,'Wind','Glance','Drift']}
 names=['frame','bgr','active','top','bottom','first','second','third','fourth','fifth','source_delta','paint_delta','change_error']
 for n,ref in grab(range(NEAR,LAST+1),False):
  img=scene.render(n)
  d=c.absdiff(ref,img);a=d[132:948]
  if n<FAR:
   slices=[np.s_[0:429,500:1400],np.s_[227:506,535:829],np.s_[200:490,1057:1314],np.s_[426:,485:1492],np.s_[389:,1500:]]
  else:
   slices=[np.s_[312:509,68:355],np.s_[240:570,946:1174],np.s_[:315,:1346],np.s_[425:,:856],np.s_[:,1392:]]
  green=ref[132:948,:,1].copy()
  painted=img[132:948,:,1].copy()
  ds=c.absdiff(green,prev_ref) if prev_ref is not None else np.zeros_like(green)
  dp=c.absdiff(painted,prev_img) if prev_img is not None else np.zeros_like(painted)
  prev_ref=green;prev_img=painted
  if n in HOLDS:assert not np.any(dp),n
  if n<CORD:
   rows.append([n,d.mean(),a.mean(),d[:132].mean(),d[948:].mean(),*[a[z].mean() for z in slices],
                ds.mean(),dp.mean(),c.absdiff(ds,dp).mean()])
  for title,ids in PAGES.items():
   if n in ids:
    tiles[title].append(paired(n,ref,img))
    if n==ids[-1]:
     save(R/(title+'.jpg'),np.vstack(tiles[title]))
     tiles[title]=[]
  for label in ('Wind','Glance','Drift'):
   ids,rect,s=detail(label)
   if n in ids:
    t=np.hstack([fit(b[rect],s) for b in (ref,img)])
    c.putText(t,str(n),(7,20),0,.56,(32,70,171),1,c.LINE_AA)
    tiles[label].append(t)
    if n==ids[-1]:
     save(R/(label+'.jpg'),np.vstack(tiles[label]))
     tiles[label]=[]
  if n in [2685,2686]:print('HELD',n,hashlib.sha256(img.tobytes()).hexdigest(),flush=True)
  if n%10==0:print(n,round(d.mean(),3),flush=True)
 rows=np.float64(rows)
 np.savetxt(R/'quality.csv',rows,fmt='%.6f',delimiter=',',header=','.join(names),comments='')
 for start,stop in [(2482,2570),(2571,2598),(2599,2607),(2608,2682),(2482,2682)]:
  group=rows[(rows[:,0]>=start)&(rows[:,0]<=stop)]
  print(start,stop,np.round(group.mean(0),3),flush=True)
if __name__=='__main__':
 if '--check' not in sys.argv:assemble()
 validate()
 if '--check' not in sys.argv:review()
