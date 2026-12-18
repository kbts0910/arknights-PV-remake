"""Assemble and test the component manifests, producing side-by-side full view comparisons."""
from paint import *
from functools import lru_cache
import sys
PARTS=['paper','snow','patina','crest','lettering','flock','swarm']
SAMPLE=[605,606,609,612,615,618,621,622,624,627,631,634,638,641,643,647,649,652,656,659,663,666,668,672,677,685,693,702,709,715,728,740]
def check_coverage(layers):
 # Full opacity must still hold after hiding every bird, motif and title overlay.
 import struct
 spans_=[]
 for ly in layers:
  if not ly['name'].startswith('R01_Wash_'):continue
  path=SOURCE.parent/ly['file']
  with path.open('rb') as fp:header=fp.read(26)
  assert header[:8]==b'\x89PNG\r\n\x1a\n' and header[25]==2,ly['name']
  w,h=struct.unpack('>II',header[16:24])
  k=np.float64(ly['keys']).T
  for n in range(int(k[0,0]),int(k[0,-1])+1):
   x,y,s,a,r=[np.interp(n,k[0],v) for v in k[1:]]
   if r or a<.99999 or x>0 or y>-TOP:continue
   if x+s*(w-1)>=W-1 and y+s*(h-1)>=H-TOP-1:spans_.append(n)
 hidden=sorted(set(range(605,847))-set(spans_))
 assert not hidden,'uncovered ground at '+str(hidden)
 out={'first':605,'last':846,'opaque_background_frames':len(set(spans_)),
      'tracks':len(layers),'textures':len({ly['file'] for ly in layers}),
      'peak_active':max(sum(ly['keys'][0][0]<=n<=ly['keys'][-1][0] for ly in layers) for n in range(605,847))}
 (QA/'validation.json').write_text(json.dumps(out,indent=1),encoding='utf8')
 print('coverage',out,flush=True)
def collect(parts,save=False):
 layers=[]
 for block in parts:
  layers.extend(json.loads((D/(block+'.json')).read_text(encoding='utf8'))['layers'])
 layers=sorted(layers,key=lambda x:x['z'])
 files={p['file'] for p in layers}
 print(len(layers),'tracks,',len(files),'assets,',round(sum((SOURCE.parent/f).stat().st_size for f in files)/1048576.,2),'MiB')
 names=set()
 for p in layers:
  assert p['name'] not in names,p['name']
  names.add(p['name'])
  k=np.float64(p['keys'])
  assert 605<=k[0,0]<=k[-1,0]<=846 and np.all(np.diff(k[:,0])>0),p['name']
  assert k.shape[1]==6 and np.all((k[:,4]>=0)&(k[:,4]<=1)) and np.isfinite(k).all(),p['name']
  assert 1<=p['z']<=30,p['name']
 if save:check_coverage(layers)
 if save:(D/'layers.json').write_text(json.dumps(dict(layers=layers),ensure_ascii=False,indent=1),encoding='utf8')
 return layers
@lru_cache(maxsize=37)
def asset(path):
 im=cv.imread(str(SOURCE.parent/path),cv.IMREAD_UNCHANGED)
 if im.shape[2]==3:im=cv.cvtColor(im,cv.COLOR_BGR2BGRA)
 return im
def expose(canvas,layer,n):
 keys=layer['keys']
 if n<keys[0][0] or n>keys[-1][0]:return
 k=np.float64(keys).T
 x,y,s,a,r=[np.interp(n,k[0],v) for v in k[1:]]
 if a<=.00001:return
 y+=TOP
 im=asset(layer['file'])
 h,w=im.shape[:2]
 t=cv.getRotationMatrix2D((0.,0.),r,s)
 t[:,2]+=[x,y]
 if r==0 and s==1 and x==round(x) and y==round(y):
  l=max(0,int(x));u=max(0,int(y));m=min(W,int(x)+w);b=min(H,int(y)+h)
  if l>=m or u>=b:return
  im=im[u-int(y):b-int(y),l-int(x):m-int(x)]
 else:
  pts=np.array([[0.,0.],[w,0.],[0.,h],[w,h]])@t[:,:2].T+t[:,2]
  l,u=np.maximum([0,0],np.floor(pts.min(0)-s).astype(int))
  m,b=np.minimum([W,H],np.ceil(pts.max(0)+s).astype(int))
  if l>=m or u>=b:return
  t[:,2]-=[l,u]
  im=cv.warpAffine(im,t,(int(m-l),int(b-u)),flags=cv.INTER_LINEAR)
 opacity=im[:,:,3].astype(U)*(a/255.)
 target=canvas[u:b,l:m]
 for i in range(3):
  band=target[:,:,i]
  band+=(im[:,:,i]-band)*opacity
def render(layers,n):
 canvas=np.zeros((H,W,3),U)
 for layer in layers:expose(canvas,layer,n)
 return u8(canvas)
def bounds2(org):
 m=np.where(org[:,:,1].mean(axis=1)>37.)[0]
 return int(m[0]),int(m[-1])+1
def pair(ref,obt,n,w):
 def label(a,tag):
  r=cv.resize(a,(w,round(w*H/W)),interpolation=cv.INTER_AREA)
  r=cv.copyMakeBorder(r,0,19,0,0,cv.BORDER_CONSTANT,value=(15,15,15))
  cv.putText(r,'%03d    %s'%(n,tag),(8,r.shape[0]-5),0,.43,(171,223,248),1,cv.LINE_AA);return r
 return np.hstack([label(ref,'Source'),label(obt,'Reconstruction')])
def compare(layers,times=SAMPLE,w=808,prefix='proof',sheets=4,single=False):
 sheets=min(len(times),sheets)
 imgs=[]
 for n,org in wide(times):
  im=render(layers,n)
  if single:dump('out%d.jpg'%n,im)
  l,r=bounds2(org)
  im[:l]=0;im[r:]=0
  p=org[l+2:r-2,:,1].astype(U);q=im[l+2:r-2,:,1].astype(U)
  gg=cv.absdiff(cv.resize(p,(240,102),interpolation=cv.INTER_AREA),cv.resize(q,(240,102),interpolation=cv.INTER_AREA)).mean()
  print(n,'avg %.1f %.1f  std %.1f %.1f   MAE %.2f / %.2f'%(p.mean(),q.mean(),p.std(),q.std(),abs(p-q).mean(),gg),flush=True)
  imgs.append(pair(org,im,n,w))
  if len(imgs)==sheets or n==times[-1]:
   dump('%s_%03d.jpg'%(prefix,n),np.vstack(imgs));imgs=[]
if __name__=='__main__':
 layers=collect(PARTS,save=True)
 if '--check' in sys.argv:compare(layers)
