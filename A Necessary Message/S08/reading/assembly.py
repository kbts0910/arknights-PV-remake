"""Assemble the edit list, validate held exposures and compare the full view."""
from palette import *
from Studio.layers import state,floats
import hashlib
PARTS=['paint','light','snow','wire','type','bleed','border']
def load(path):return json.loads(path.read_text(encoding='utf8'))['layers']

def assemble():
 st=stack()
 for folder in PARTS:
  group=load(D/folder/'layers.json')
  print(folder,len(group),flush=True)
  st.layers.extend(group)
 st.layers.sort(key=lambda v:v['z'])
 st.dump()
 return st.layers

def validate():
 ls=load(D/'layers.json')
 assert len({o['name'] for o in ls})==len(ls)
 files=set()
 for o in ls:
  assert o['file'].startswith('S08/reading/')
  p=ROOT/o['file']
  assert p.is_file() and p.stat().st_size>64,p
  files.add(p)
  rows=np.array(o['keys'])
  assert rows.shape[1]==6 and FIRST<=rows[0,0]<=rows[-1,0]<=LAST
  assert np.all(np.diff(rows[:,0])>0) and np.all(np.isfinite(rows)),o['name']
  assert np.all((rows[:,3]>0)&(rows[:,4]>=0)&(rows[:,4]<=1.))
 total=sum(p.stat().st_size for p in files)
 scene=Scene([D/'layers.json'],origin=0,h=1080)
 assert len(scene.byframe)==LAST-FIRST+1
 print('TRACKS',len(ls),'ARTWORK',len(files),'MiB',round(total/1024**2,3),
       'Z',min(v['z'] for v in ls),max(v['z'] for v in ls))
 for n in HOLDS:
  a={o['file']:k for o,k in scene.byframe[n-1]}
  b={o['file']:k for o,k in scene.byframe[n]}
  assert a==b,(n,set(a)^set(b),[k for k in a.keys()&b.keys() if a[k]!=b[k]])
  print('LOCK',n-1,n,len(a))
 for n in [FIRST,3068,3143,3144,3175,3268,3271,3272,LAST]:
  full=scene.render(n)
  digest=hashlib.sha256(full.tobytes()).hexdigest()
  if n==3271:previous=digest
  if n==3272:assert previous==digest
  print('SHA256',n,digest,flush=True)
 return scene

def paired(n,b,f,scale=.39):
 x=fit(b,scale)
 y=fit(f,scale)
 for out,tag in [(x,'REFERENCE'),(y,'S08 / READING')]:
  c.putText(out,'%04d     %.2fs     %s'%(n,n/25.,tag),(15,29),0,.59,(205,204,196),1,c.LINE_AA)
 return np.hstack([x,y])

def detail(name):
 if name=='Letter':
  return [3062,3076,3116,3144,3188,3239,3282],np.s_[132:600,879:1335],.8
 if name=='Wind':
  return [3062,3079,3106,3144,3170,3211,3248,3282],np.s_[382:938,1348:1920],.78
 if name=='Hook':
  return [3062,3097,3143,3144,3152,3169,3221,3282],np.s_[132:948,50:808],.53

PAGES={'Memory':[3062,3067,3068,3075,3079],
       'Brush':[3083,3096,3108,3125,3143],
       'Crossing':[3144,3147,3151,3164,3174],
       'Travelling':[3175,3177,3178,3181,3186],
       'Dissolve':[3205,3232,3263,3268,3282]}
STUDIES=('Letter','Wind','Hook')
def review(scene):
 prev_ref=prev_img=None
 rows=[]
 tiles={k:[] for k in [*PAGES,*STUDIES]}
 names=['frame','bgr','active','top','bottom','type','ink','head','hands','snow','source_delta','paint_delta','change_error','outliers']
 for n,ref in grab(range(FIRST,LAST+1),False):
  img=scene.render(n)
  d=c.absdiff(ref,img);a=d[132:948]
  slices=[np.s_[0:465,:763],np.s_[351:,557:1152],np.s_[0:329,908:1276],np.s_[210:568,916:1248],np.s_[:,1410:]]
  green=ref[132:948,:,1].copy()
  painted=img[132:948,:,1].copy()
  ds=c.absdiff(green,prev_ref) if prev_ref is not None else np.zeros_like(green)
  dp=c.absdiff(painted,prev_img) if prev_img is not None else np.zeros_like(painted)
  prev_ref=green;prev_img=painted
  if n in HOLDS:assert not np.any(dp),n
  rows.append([n,d.mean(),a.mean(),d[:132].mean(),d[948:].mean(),*[a[z].mean() for z in slices],
               ds.mean(),dp.mean(),c.absdiff(ds,dp).mean(),np.sum(a[:,:,1]>50)])
  for title,ids in PAGES.items():
   if n in ids:
    tiles[title].append(paired(n,ref,img))
    if n==ids[-1]:
     save(R/(title+'.jpg'),np.vstack(tiles[title]))
     tiles[title]=[]
  for label in STUDIES:
   ids,rect,s=detail(label)
   if n in ids:
    t=np.hstack([fit(b[rect],s) for b in (ref,img)])
    c.putText(t,str(n),(7,20),0,.56,(32,70,171),1,c.LINE_AA)
    tiles[label].append(t)
    if n==ids[-1]:
     save(R/(label+'.jpg'),np.vstack(tiles[label]))
     tiles[label]=[]
  if n%10==0:print(n,round(d.mean(),3),int(rows[-1][-1]),flush=True)
 rows=np.float64(rows)
 np.savetxt(R/'quality.csv',rows,fmt='%.6f',delimiter=',',header=','.join(names),comments='')
 for start,stop in [(3062,3067),(3068,3143),(3144,3174),(3175,3185),(3186,3267),(3268,3282),(FIRST,LAST)]:
  group=rows[(rows[:,0]>=start)&(rows[:,0]<=stop)]
  print(start,stop,np.round(group.mean(0),3),flush=True)
if __name__=='__main__':
 if '--check' not in sys.argv:assemble()
 scene=validate()
 if '--check' not in sys.argv:review(scene)
