"""Coordinates and cutout studies of the overlapping boot and cloak."""
from .study import *
from functools import lru_cache
from Studio.layers import Stack,Scene
@lru_cache(1)
def film():return footage(399,466)
def frame(n):return film()[n-399]
CUES=[402,406,409,412,415,418,421,424,427,431,434,437,441,443,446,449,452]
def guide():
 for n in CUES:
  q=frame(n).copy()
  a=q.copy()
  for i in range(100,1920,100):
   c.line(a,(i,0),(i,559),(48,78,167),1)
   for y in [28,295,533]:
    c.putText(a,str(i),(i-18,y),0,.67,(31,54,162),2,c.LINE_AA)
  for j in range(100,560,100):
   c.line(a,(0,j),(1919,j),(61,127,196),1)
   for x in [7,1001,1843]:c.putText(a,str(j),(x,j+8),0,.67,(158,34,39),1,c.LINE_AA)
  c.putText(a,str(n),(20,49),0,1.,(38,47,181),2,c.LINE_AA)
  save(S/f'g_{n}.jpg',a)
 for start in [0,4,8,12,16]:
  sets=[fit(read(S/f'g_{k}.jpg'),.52) for k in CUES[start:start+4]]
  save(S/f'seams_{start}.jpg',np.vstack(sets))
if __name__=='__main__':guide()
