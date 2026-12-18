"""Torch, ramparts and the approaching fire at 25 fps."""
from Studio.source import *
from Studio.layers import Scene,Stack,state
import json,hashlib
D=ROOT/'S11/beacon'
R=D/'review'
FIRST,LAST=3912,4117
def stack(folder=D,first=FIRST,last=LAST):return Stack(folder,first,last,0,(1920,1080))
def frames(ids):
 for n,b in grab(ids,False):yield n,b[132:948]
def active(n):return next(frames([n]))[1]
def full(n):return next(grab([n],False))[1]
def timing():
 R.mkdir(exist_ok=True,parents=True)
 prev=None
 rows=[]
 sections=np.s_[132:948]
 boxes=[np.s_[:132],np.s_[948:],np.s_[132:948],np.s_[140:910,16:576],np.s_[245:861,825:1173],np.s_[145:459,1298:1640],np.s_[635:945,0:1920]]
 crops=[];page=[]
 ids=[3912,3923,3938,3951,3965,3980,3996,4008,4010,4012,4015,4017,4028,4047,4061,4073,4080,4082,4084,4086,4088,4093,4097,4101,4105,4108,4111,4113,4115,4117]
 for n,b in grab(range(FIRST-1,LAST+2),False):
  if n in ids:
   out=fit(b,.24)
   c.putText(out,str(n),(5,18),0,.52,(149,190,222),1,c.LINE_AA)
   page.append(out)
  if prev is not None:
   d=c.absdiff(b,prev)
   rows.append([n,*[d[t].mean() for t in boxes],*[b[t][:,:,1].mean() for t in boxes],d.max(),b[sections].min(),b[sections].max()])
   if d.mean()<1.6 or d.mean()>8.:print(n,'MAE',round(d.mean(),3),'active',round(d[sections].mean(),3),'max',d.max(),'G',round(b[sections][:,:,1].mean(),2),flush=True)
  prev=b
 np.savetxt(R/'timing.csv',rows,delimiter=',',fmt='%.6f')
 save(R/'Timing.jpg',np.vstack([np.hstack(page[j:j+3]) for j in range(0,len(page),3)]))
if __name__=='__main__':timing()

HOLDS=[3931,3956,3980,4004,4029,4053,4078,4102]
A0,A1=3912,4007
B0,B1=4018,4080
C0,C1=4088,4113
REF=(3970,4044)
def hold(n):return n-1 if n in HOLDS else n
def step(n):return n-sum(n>=h for h in HOLDS)
def age(n,shot=0):return step(n)-step(REF[shot])
def takes(lo=FIRST,hi=LAST):
 for n in range(lo,hi+1):
  if n not in HOLDS:yield n,min(n+int(n+1 in HOLDS),hi)
def clean(shot):return ((A0,A1),(B0,B1))[shot]
def extent(shot):return ((FIRST,B0-1),(A1+1,C0-1))[shot]
