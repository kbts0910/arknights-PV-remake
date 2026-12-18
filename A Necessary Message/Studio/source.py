"""Left-closed source frame ranges at 25 fps. Files live only in the local project."""
from pathlib import Path
import sys,os
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'.tools'))
import numpy as np, cv2 as c
c.setNumThreads(3)
SOURCE=ROOT/'A Necessary Message.mp4'
ACTIVE=np.s_[256:816,:]
CACHE=ROOT/'Session08'/'cache'
CACHE.mkdir(exist_ok=True,parents=True)
def grab(ids,crop=True):
 ids=set(ids)
 v=c.VideoCapture(str(SOURCE))
 assert v.isOpened()
 v.set(c.CAP_PROP_POS_FRAMES,int(min(ids)))
 for n in range(min(ids),max(ids)+1):
  if not v.grab():raise RuntimeError(n)
  if n not in ids:continue
  ok,im=v.retrieve()
  if not ok:raise RuntimeError(n)
  yield n,(im[ACTIVE].copy() if crop else im)
 v.release()
def footage(start,stop,region=(0,0,1920,560)):
 x,y,w,h=region
 f=CACHE/f'cam_{start}_{stop}_{x}_{y}_{w}_{h}.npy'
 if not f.exists():
  tmp=f.with_suffix('.tmp')
  samples=np.lib.format.open_memmap(tmp,dtype=np.uint8,mode='w+',shape=(stop-start,h,w,3))
  for n,b in grab(range(start,stop),crop=False):
   b=b[256+y:256+y+h]
   samples[n-start]=b[:,x:x+w]
  samples.flush();del samples
  os.replace(tmp,f)
 return np.load(f,mmap_mode='r')
def mat(sz):return np.zeros((sz[1],sz[0],4),np.uint8)
def u8(a):return np.clip(np.rint(a),0,255).astype('uint8')
def unit(a):return np.clip(a,0.,1.)
def save(path,im):
 p=Path(path)
 p.parent.mkdir(parents=True,exist_ok=True)
 assert c.imwrite(str(p),im,([c.IMWRITE_PNG_COMPRESSION,3] if p.suffix.lower()=='.png' else [c.IMWRITE_JPEG_QUALITY,97]))
 return p
def read(p):return c.imread(str(p),-1)
def fit(im,scale):return c.resize(im,None,fx=scale,fy=scale,interpolation=c.INTER_AREA if scale<1 else c.INTER_CUBIC)
def flags(im):
 b,g,r=c.split(im)
 return c.subtract(r,b)
if __name__=='__main__':
 a,b=map(int,sys.argv[1:3])
 arr=footage(a,b)
 print(arr.shape)
