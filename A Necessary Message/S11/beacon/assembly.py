"""Link disjoint depths, check exposure holds and compare uncropped frames."""
from palette import *
from camera import adjust
from Studio.layers import state,floats
import hashlib
PARTS=[
 ('ceiling0',3912,4017),('air0',3912,4017),('bronze0',3912,4017),
 ('mix0',4008,4017),
 ('ceiling1',4018,4087),('air1',4018,4087),('relief',4018,4087),('rampart',4018,4087),
 ('mix1',4081,4087),('street',4088,4113),('flare',4114,4117),('aperture',3912,4114)]
def load(path):return json.loads(path.read_text(encoding='utf8'))['layers']
def limit(obj,lo,hi):
 keys=obj['keys']
 start=max(lo,keys[0][0]);stop=min(hi,keys[-1][0])
 if start>stop:return None
 seq=[k for k in keys if start<k[0]<stop]
 for n in sorted({start,stop}):seq.append(floats([n]+state(keys,n)))
 seq.sort()
 return dict(obj,keys=seq)
def assemble():
 st=stack()
 for folder,a,b in PARTS:
  full=load(D/folder/'layers.json')
  group=[piece for obj in full if (piece:=limit(adjust(obj),a,b)) is not None]
  print('group',folder,len(group),flush=True)
  st.layers.extend(group)
 st.layers.sort(key=lambda v:v['z'])
 st.dump()
 return st.layers
def validate():
 ls=load(D/'layers.json')
 assert len({o['name'] for o in ls})==len(ls)
 files=set()
 for o in ls:
  assert o['file'].startswith('S11/beacon/')
  p=ROOT/o['file']
  assert p.is_file() and p.stat().st_size>64,p
  import struct
  with p.open('rb') as h:
   header=h.read(32)
  w,height=struct.unpack('>II',header[16:24])
  assert not (w==1920 and height>=816),(p,w,height)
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
 for n in [FIRST,4008,4013,4017,4081,4084,4087,4101,4102,4114,4115,LAST]:
  full=scene.render(n)
  digest=hashlib.sha256(full.tobytes()).hexdigest()
  if n==4101:previous=digest
  if n==4102:assert previous==digest
  print('SHA256',n,digest,flush=True)
 return scene


def paired(n,b,f,scale=.39):
 board=[]
 for img,tag in [(b,'REFERENCE'),(f,'S11 / BEACON')]:
  p=fit(img,scale)
  t=np.full((35,p.shape[1],3),19,'uint8')
  c.putText(t,'%04d     %.2fs     %s'%(n,n/25.,tag),(15,24),0,.59,(205,204,196),1,c.LINE_AA)
  board.append(np.vstack([t,p]))
 return np.hstack(board)
def detail(name):
 if name=='Copper':
  return [3912,3930,3966,3999,4007,4011,4017],np.s_[132:702,935:1518],.91
 if name=='Watch':
  return [4018,4033,4044,4067,4079,4080,4085],np.s_[408:890,756:1419],.79
 if name=='Threshold':
  return [4085,4087,4088,4090,4093,4096,4099],np.s_[471:948,491:1768],.55
PAGES={'Bronze':[3912,3930,3970,3999,4007],
       'Arch':[4008,4010,4013,4015,4017],
       'Embers':[4018,4033,4053,4067,4080],
       'Pursuit':[4081,4083,4085,4087,4088],
       'Sweeping':[4090,4094,4097,4101,4108],
       'Whiteout':[4113,4114,4115,4116,4117]}
STUDIES=('Copper','Watch','Threshold')
def review(scene):
 prev_ref=prev_img=None
 rows=[]
 tiles={k:[] for k in [*PAGES,*STUDIES]}
 names=['frame','bgr','active','top','bottom','roof','ash','face','fire','feet','source_delta','paint_delta','change_error','outliers']
 for n,ref in grab(range(FIRST,LAST+1),False):
  img=scene.render(n)
  d=c.absdiff(ref,img);a=d[132:948]
  slices=[np.s_[399:677,:],np.s_[:251,695:1290],np.s_[68:487,930:1157],np.s_[:282,1248:1532],np.s_[610:,:]]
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
 for start,stop in [(3912,4007),(4008,4017),(4018,4080),(4081,4087),(4088,4113),(4114,4117),(FIRST,LAST)]:
  group=rows[(rows[:,0]>=start)&(rows[:,0]<=stop)]
  print(start,stop,np.round(group.mean(0),3),flush=True)
if __name__=='__main__':
 if '--check' not in sys.argv:assemble()
 scene=validate()
 if '--check' not in sys.argv:review(scene)
