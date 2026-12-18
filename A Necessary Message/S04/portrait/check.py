"""Local comparison preview of the editable materials. No film frames enter render()."""
from art import *
import sys
PARTS=['body','petal','rim','screen','type','captions','light']
TIMES=[1327,1328,1330,1332,1335,1339,1345,1356,1361,1365,1373,1384,1395,1400,1407,1413,1425,1428,1432,1435,1441,1455,1467,1476]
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
  assert 1327<=k[0,0]<=k[-1,0]<=1476 and np.all(np.diff(k[:,0])>0),p['name']
  assert k.shape[1]==6 and np.all((k[:,4]>=0)&(k[:,4]<=1)) and np.isfinite(k).all(),p['name']
  assert 1<=p['z']<=30,p['name']
 if save:(D/'layers.json').write_text(json.dumps(dict(layers=layers),ensure_ascii=False,indent=1),encoding='utf8')
 return layers
@lru_cache(maxsize=30)
def asset(path):
 im=cv.imread(str(PROJECT/path),cv.IMREAD_UNCHANGED)
 if im.shape[2]==3:im=cv.cvtColor(im,cv.COLOR_BGR2BGRA)
 return im
def expose(canvas,layer,n):
 keys=layer['keys']
 if n<keys[0][0] or n>keys[-1][0]:return
 k=np.float64(keys).T
 x,y,s,a,r=[np.interp(n,k[0],v) for v in k[1:]]
 if a<=.00001:return
 y+=256.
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

def frames(layers,n):
 return [p for p in layers if p['keys'][0][0]<=n<=p['keys'][-1][0]]
def compare(layers,times=TIMES,w=690,tag='proof',limit=3,full=False):
 buf=[];stats=[]
 for n,org in grab(times):
  src=org[132:948,:,1].astype(U)
  out=render(layers,n)
  if full:dump('out%04d'%n,out)
  dst=out[132:948,:,1].astype(U)
  e=abs(src-dst);rows=[n,src.mean(),dst.mean(),e.mean(),np.median(e),np.percentile(e,90),abs(area(src,(320,136))-area(dst,(320,136))).mean(),e[132:544,773:1123].mean()]
  print('%d  means %.1f %.1f  abs %.2f median %.2f p90 %.2f low %.2f face %.2f'%tuple(rows),flush=True)
  stats.append(rows)
  buf.append(np.hstack([block(org,'Source %04d'%n,w),block(out,'Reconstruction %04d'%n,w)]))
  if len(buf)>=limit or n==max(times):
   dump('%s_%04d'%(tag,n),np.vstack(buf));buf=[]
 np.savetxt(str(QA/(tag+'.csv')),stats,fmt='%.4f',delimiter=',',header='frame,source_mean,remake_mean,mae,median,p90,mae320,face_mae')
if __name__=='__main__':
 p=collect(PARTS,True)
 if '--check' in sys.argv:compare(p)
