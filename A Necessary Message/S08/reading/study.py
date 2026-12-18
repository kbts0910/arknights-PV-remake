"""S08 / Reading. Registration, exposure timing and colour keys at 25 fps."""
from Studio.source import *
from Studio.layers import Scene,Stack,state
import json,hashlib
D=ROOT/'S08/reading'
R=D/'review'
FIRST,LAST=3062,3282
def stack(folder=D,first=FIRST,last=LAST):return Stack(folder,first,last,0,(1920,1080))
def frames(ids):
 for n,b in grab(ids,False):yield n,b[132:948]
def active(n):return next(frames([n]))[1]
def layouts():
 R.mkdir(exist_ok=True,parents=True)
 prev=None
 a=[]
 plates=[]
 look=[3062,3067,3074,3080,3093,3109,3126,3138,3140,3141,3142,3144,3146,3150,3155,3162,3169,3176,3179,3182,3186,3190,3201,3218,3234,3250,3264,3270,3277,3282]
 boxes=[np.s_[0:132],np.s_[948:1080],np.s_[132:948],np.s_[132:559,11:829],np.s_[559:941,7:849],np.s_[140:654,887:1288],np.s_[642:930,915:1360],np.s_[168:934,1540:1898]]
 for n,b in grab(range(FIRST-1,LAST+2),False):
  if n in look:
   save(R/'source'/('F%d.jpg'%n),b)
   plate=fit(b,.24)
   c.putText(plate,str(n),(6,22),0,.56,(211,206,188),1,c.LINE_AA)
   plates.append(plate)
  g=b[:,:,1].copy()
  if prev is not None:
   diff=c.absdiff(g,prev)
   a.append([n,*[diff[t].mean() for t in boxes],*[g[t].mean() for t in boxes]])
  prev=g
  if n%20==0:print(n,flush=True)
 np.savetxt(R/'timing.csv',a,delimiter=',',fmt='%.5f')
 save(R/'Shot.jpg',np.vstack([np.hstack(plates[i:i+3]) for i in range(0,len(plates),3)]))
if __name__=='__main__':layouts()

HOLDS=[3077,3101,3126,3150,3174,3199,3223,3248,3272]
def hold(n):return n-1 if n in HOLDS else n
def step(n):return n-sum(n>=t for t in HOLDS)
def age(n):return step(n)-step(3144)
