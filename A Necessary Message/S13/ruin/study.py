"""Projection studies of the broken monument and its nine views."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Studio.source import *
from Studio.layers import Stack,Scene,draw,over,state,textures,floats
import hashlib,json
D=ROOT/'S13/ruin'
R=D/'review'
FIRST=4521
LAST=4810
CUTS={'crown':(4521,4571),'handle':(4572,4581),'scarlet':(4582,4594),'splinter':(4595,4618),
      'storm':(4619,4670),'grip':(4671,4680),'earth':(4681,4692),'sun':(4693,4713),'fallen':(4714,4810)}
STARTS=[q[0] for q in CUTS.values()]
def shot(n):
 return next(name for name,(a,b) in CUTS.items() if a<=n<=b)
def stack(folder=D,first=FIRST,last=LAST):return Stack(folder,first,last,0,(1920,1080))
def frames(ids):yield from grab(ids,False)
def full(n):return next(frames([n]))[1]
def scan():
 R.mkdir(parents=True,exist_ok=True)
 prev=None
 data=[]
 for n,b in frames(range(FIRST-1,LAST+2)):
  if prev is not None:
   diff=c.absdiff(prev,b)
   masks=[diff[:287],diff[412:668],diff[815:],diff[:,:575],diff[:,680:1216],diff[:,1432:]]
   g,r=b[:,:,1],b[:,:,2]
   paper=np.uint8((g>191)&(b[:,:,0]>162)&(r>201))
   rows=paper.sum(axis=1)
   red=np.uint8((r>153)&(r.astype('float32')-g>56.)&(g<136))
   record=[n,diff.mean(),*[p.mean() for p in masks],np.sum(diff[:,:,1]>31),paper.sum(),np.sum(red),np.argmax(rows),np.mean(g)]
   data.append(record)
   if diff.mean()<2.15 or n in STARTS or n in [4541,4566,4590,4615,4639,4663,4664,4688,4712,4737,4761,4786,4810]:
    print(n,np.round(record[1:8],3),record[8:10],flush=True)
  prev=b
 np.savetxt(R/'timing.csv',data,delimiter=',',fmt='%.5f',header='n,d,top,middle,foot,left,centre,right,changed,paper,red,row,green',comments='')
if __name__=='__main__':scan()

# Duplicate body exposures split into exact holds and those traversed by
# a changing light beam. Only the latter need an independent glow update.
HOLDS=[4590,4615,4712,4737,4761,4786,4810]
RELIT=[4542,4566,4639,4664,4688]
POSE=sorted(HOLDS+RELIT)
def hold(n):return n-1 if n in POSE else n
def step(n):return n-sum(n>=v for v in POSE)
def age(n,ref):return step(n)-step(ref)
def takes(lo=FIRST,hi=LAST):
 for n in range(lo,hi+1):
  if n not in POSE:yield n,min(hi,n+int(n+1 in POSE))
def exposed(lo=FIRST,hi=LAST):
 for n in range(lo,hi+1):
  if n not in HOLDS:yield n,min(hi,n+int(n+1 in HOLDS))
