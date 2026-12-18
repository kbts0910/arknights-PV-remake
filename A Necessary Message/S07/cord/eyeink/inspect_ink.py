"""Register the dark stroke against the moving eye of the lower knot."""
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from Studio.layers import Scene,Stack,draw,over,textures
from Studio.source import *
c.setNumThreads(1)
BOOK=json.loads((D.parent/'layers.json').read_text(encoding='utf-8-sig'))
BASE={'layers':[o for o in BOOK['layers'] if not o['file'].replace('\\','/').startswith('S07/cord/eyeink/')]}
original=Scene([BASE],0,1080)
FIRST=2855
LAST=2858
RECT=(975,379,1335,674)
def crop(im,box=RECT):
 x,y,r,b=box
 return im[y:b,x:r]
def current(n,scope=RECT):
 p=np.zeros((scope[3]-scope[1],scope[2]-scope[0],3),'uint8')
 for o,a in original.byframe[n]:
  draw(p,textures.get(o['file']),[a[0]-scope[0],a[1]-scope[1],*a[2:]],0)
 return p
def inspect():
 tiles=[]
 for n,src in grab(range(2852,2862),False):
  front=crop(src)
  q=current(n)
  d=c.absdiff(front,q)
  t=np.hstack([front,q,u8(d*1.6)])
  c.putText(t,str(n),(7,23),0,.66,(40,40,55),1,c.LINE_AA)
  tiles.append(t)
  print(n,d.mean(),c.countNonZero((front[:,:,2]<70).astype('uint8')),c.countNonZero((q[:,:,2]<70).astype('uint8')),flush=True)
  if len(tiles)==5:save(D/f'Gate_{n}.jpg',np.vstack(tiles));tiles=[]
if __name__=='__main__':inspect()
