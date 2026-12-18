"""Build independent reels and a combined scene. Validate timing, coordinates and alpha."""
from study import *
from camera import apply
import struct
VOLUMES={'collapse':(4521,4713),'overhead':(4714,4810),'layers':(4521,4810)}
def load(path):return json.loads(path.read_text(encoding='utf8'))['layers']
def combine(volume):
 lo,hi=VOLUMES[volume]
 st=stack(D,lo,hi)
 for name,(a,b) in CUTS.items():
  if a<lo or b>hi:continue
  pieces=load(D/name/'layers.json')
  assert all(a<=v['keys'][0][0]<=v['keys'][-1][0]<=b for v in pieces)
  st.layers.extend(apply(v) for v in pieces)
  print(name,len(pieces),flush=True)
 st.layers.sort(key=lambda v:v['z'])
 st.dump(volume+'.json')
def verify(volume):
 lo,hi=VOLUMES[volume]
 artwork=load(D/(volume+'.json'))
 assert len({v['name'] for v in artwork})==len(artwork)
 files=set()
 for o in artwork:
  assert o['file'].startswith('S13/ruin/')
  f=ROOT/o['file']
  with f.open('rb') as stream:header=stream.read(32)
  w,h=struct.unpack('>II',header[16:24])
  assert w>0 and h>0 and (w,h)!=(1920,1080),(o['name'],w,h)
  files.add(f)
  rows=np.float64(o['keys'])
  assert rows.shape[1]==6 and lo<=rows[0,0]<=rows[-1,0]<=hi
  assert np.all(np.isfinite(rows)) and np.all(np.diff(rows[:,0])>0),o['name']
  assert np.all((rows[:,3]>0)&(rows[:,4]>=0)&(rows[:,4]<=1.))
 total=sum(f.stat().st_size for f in files)
 print(volume,'TRACKS',len(artwork),'ARTWORK',len(files),'MiB',round(total/1024**2,3),
       'Z',min(o['z'] for o in artwork),max(o['z'] for o in artwork),flush=True)
 scene=Scene([{'layers':artwork}],origin=0,h=1080)
 assert set(scene.byframe)==set(range(lo,hi+1))
 for n in POSE:
  if not lo<=n<=hi:continue
  a={o['file']:pose for o,pose in scene.byframe[n-1]}
  b={o['file']:pose for o,pose in scene.byframe[n]}
  if n in HOLDS:
   assert a==b,n
  else:
   assert len(b)==len(a)+1 and all(b[f]==v for f,v in a.items()),n
  print('LOCK',n-1,n,len(a),len(b),flush=True)
 return scene
def paired(n,b,f,scale=.39):
 row=[]
 for img,tag in [(b,'ORIGINAL'),(f,'S13 / RUIN')]:
  view=fit(img,scale)
  edge=np.full((33,view.shape[1],3),18,'uint8')
  c.putText(edge,'%04d      %.2fs      %s'%(n,n/25.,tag),(15,23),0,.55,(202,202,198),1,c.LINE_AA)
  row.append(np.vstack([edge,view]))
 return np.hstack(row)
PAGES={
 'Gilt':[4521,4526,4542,4550,4566,4571],
 'Shift':[4572,4574,4577,4581,4582],
 'Red':[4587,4590,4594,4595,4596],
 'Cold':[4601,4607,4615,4618,4619],
 'Particles':[4621,4638,4639,4644,4657,4664],
 'Falling':[4670,4671,4673,4676,4680,4681],
 'Iris':[4685,4686,4688,4689,4690,4692],
 'Eclipse':[4693,4698,4703,4712,4713],
 'Rubble':[4714,4726,4737,4754,4761],
 'Promise':[4762,4763,4764,4786,4808,4809,4810]}
def details():
 return {
  'Copper':([4521,4527,4550,4566,4571],np.s_[88:771,590:1379],.9),
  'MovingCut':([4619,4638,4644,4657,4670],np.s_[383:963,810:1880],.66),
  'Circle':([4689,4690,4691,4705,4713],np.s_[98:1073,1178:1920],.83),
  'Split':([4714,4739,4754,4778,4809],np.s_[279:916,406:1456],.68)}
def evaluate(volume,scene):
 lo,hi=VOLUMES[volume]
 prev=None;paint=None
 rows=[]
 names=['n','mean','top','middle','bottom','left','mid','right','source_delta','cel_delta','delta_error','green_outliers','hot']
 tiles={k:[] for k in [*PAGES,*details()]}
 for n,ref in frames(range(lo,hi+1)):
  img=scene.render(n)
  d=c.absdiff(ref,img)
  boxes=[d[:225],d[406:737],d[880:],d[:,:625],d[:,674:1248],d[:,1307:]]
  g1=ref[:,:,1].copy();g2=img[:,:,1].copy()
  ds=c.absdiff(g1,prev) if prev is not None else np.zeros_like(g1)
  dp=c.absdiff(g2,paint) if paint is not None else np.zeros_like(g2)
  prev,paint=g1,g2
  if n in HOLDS:assert not np.any(dp),(n,int(np.max(dp)))
  if n in RELIT:assert np.any(dp),n
  rows.append([n,d.mean(),*[v.mean() for v in boxes],ds.mean(),dp.mean(),c.absdiff(ds,dp).mean(),
                   (d[:,:,1]>37).sum(),np.count_nonzero(img[:,:,2]>202)])
  for title,ids in PAGES.items():
   if n in ids:
    tiles[title].append(paired(n,ref,img))
    if n==ids[-1]:
     save(R/(title+'.jpg'),np.vstack(tiles[title]))
     tiles[title]=[]
  for tag,(ids,rect,s) in details().items():
   if n in ids:
    t=np.hstack([fit(b[rect],s) for b in (ref,img)])
    c.putText(t,str(n),(7,21),0,.55,(205,178,99),1,c.LINE_AA)
    tiles[tag].append(t)
    if n==ids[-1]:
     save(R/(tag+'.jpg'),np.vstack(tiles[tag]))
     tiles[tag]=[]
  if n%10==0 or n in STARTS or n in POSE or n==hi:
   print('proof',n,np.round(rows[-1][1:4],3),'motion',np.round(rows[-1][8:11],3),flush=True)
  if n in STARTS or n==hi:print('sha',n,hashlib.sha256(img.tobytes()).hexdigest(),flush=True)
 a=np.float64(rows)
 path=R/('quality.csv' if volume=='layers' else volume+'.csv')
 np.savetxt(path,a,delimiter=',',fmt='%.6f',header=','.join(names),comments='')
 for l,r in [*CUTS.values(),(lo,hi)]:
  if not lo<=l<=r<=hi:continue
  part=a[(a[:,0]>=l)&(a[:,0]<=r)]
  print('mean',l,r,np.round(part.mean(0),3),flush=True)
def join():
 a=load(D/'collapse.json');b=load(D/'overhead.json')
 group=sorted(a+b,key=lambda v:v['z'])
 (D/'layers.json').write_text(json.dumps({'layers':group},ensure_ascii=False),encoding='utf8')
 merged=(R/'collapse.csv').read_text().splitlines()+(R/'overhead.csv').read_text().splitlines()[1:]
 assert len(merged)==291
 (R/'quality.csv').write_text('\n'.join(merged)+'\n')
 verify('layers')
 q=np.loadtxt(R/'quality.csv',delimiter=',',skiprows=1)
 print('TOTAL',np.round(q.mean(0),4),'HIGH',q[np.argmax(q[:,1])])
if __name__=='__main__':
 if '--join' in sys.argv:join()
 else:
  volumes=[key for key in sys.argv[1:] if key in VOLUMES] or ['collapse','overhead']
  for vol in volumes:
   if '--check' not in sys.argv and '--review' not in sys.argv:combine(vol)
   scene=verify(vol)
   if '--link' not in sys.argv and '--check' not in sys.argv:evaluate(vol,scene)
  if set(volumes)=={'collapse','overhead'} and not any(flag in sys.argv for flag in ('--check','--review','--link')):join()
