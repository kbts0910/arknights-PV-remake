"""Optional, small local diffusion layers for Blender.

These RGBA sprites are made from the reconstructed drawing itself. Omit them
when using player.py, which has its own full-resolution lens pass.
"""
from art import *
sys.path.insert(0,str(PROJECT))
from S06.mural.player import compose,diffusion,optical
BLOOM=D/'optics'
def bake(first,last):
 p=Plan()
 BLOOM.mkdir(exist_ok=True,parents=True)
 discs,_,_=optical()
 area_sum=[]
 for n in range(first,last+1):
  if n in HOLD:continue
  alpha=discs[n-START,:,:,0]
  if np.max(alpha)<.29 or np.mean(alpha)<.0012:continue
  im,_=compose(n)
  small,field=diffusion(im,n)
  colour=area(small,(320,136))
  a=clip((up(field,(320,136))-.097)*1.124)
  a[:2]=0.;a[-2:]=0.
  area_sum.append(np.mean(a>.05))
  if not np.any(a>.048):continue
  tex,l,t=trim(paint(colour,a),pad=2)
  tex[tex[:,:,3]==0,:3]=0
  name='MuralDefocus_'+str(n)
  file=BLOOM/(name+'.png')
  put(file,tex)
  asset=(file.relative_to(PROJECT).as_posix(),0,0)
  m=n+int(n+1 in HOLD)
  p.expose(name,asset,21.21,n,m,l*6,132+6*t,6.,plane='local_bloom')
  if n%12==0:print(n,'diffuse',round(area_sum[-1],4),flush=True)
 p.finish('bloom_'+str(first))
def merge():
 records=[]
 for path in sorted(D.glob('bloom_*.json')):
  records+=json.loads(path.read_text(encoding='utf8'))['layers']
 layers=[];seen=set();size=0
 for o in records:
  n=o['keys'][0][0]
  if n in seen:raise ValueError('duplicate bloom key '+str(n))
  seen.add(n)
  f=PROJECT/o['file'];img=cv.imread(str(f),-1);size+=img.nbytes
  assert img.ndim==3 and img.shape[2]==4
  assert not np.any(img[:,:,3]>0) or np.mean(img[:,:,3]>0)<.996,n
  layers.append(o)
 print('optional layers',len(layers),'unpacked MiB',round(size/1048576.,1))
 (D/'optics.json').write_text(json.dumps(dict(layers=layers),ensure_ascii=False),encoding='utf8')
if __name__=='__main__':
 if len(sys.argv)==3:bake(int(sys.argv[1]),int(sys.argv[2]))
 else:merge()
