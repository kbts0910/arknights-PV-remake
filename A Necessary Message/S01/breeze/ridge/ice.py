"""Exposure plate including the snow grading beneath the new strokes."""
from plates import *
import functools
FROST=json.loads((S01/'frost/layers.json').read_text(encoding='utf8'))['layers']
@functools.lru_cache(7)
def glass(f):
 im=cv.imread(str(BASE/f),-1)
 assert im is not None and im.shape[2]==4
 return im
def plate(n,suppress=True):
 out=np.zeros((560,1920,3),'uint8')
 for ob in sorted(ORIGINAL+FROST,key=lambda ob:ob['z']):
  k=state(ob['keys'],n)
  if k is None or k[3]<.0001:continue
  if suppress and ob['name'] in REMOVE:continue
  if ob['file'].startswith('S01/'):
   src=glass(ob['file'])
  else:
   src=load(ob['file']);k[1]-=256.
  draw(out,src,k,256)
 return out
