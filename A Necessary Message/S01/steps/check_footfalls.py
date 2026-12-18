from pathlib import Path
import shot
import numpy as np,cv2 as cv,shot
from types import ModuleType
cv.setNumThreads(2)
base=ModuleType("old")
base.__file__=shot.__file__
exec(Path('v1/shot.py').read_text(),vars(base))
v=cv.VideoCapture('../../A Necessary Message.mp4')
v.set(cv.CAP_PROP_POS_FRAMES,350)
data=[]
for n in range(350,432):
 ok,img=v.read()
 if n<359 or n not in shot.CUES: continue
 ref=cv.cvtColor(img[256:816],cv.COLOR_BGR2GRAY)
 scores=[]
 for mod in [base,shot]:
  pred=cv.cvtColor(mod.render(n),cv.COLOR_RGB2GRAY)
  a,b=ref<135,pred<135
  scores.append(float((a&b).sum()/(a|b).sum()))
 data.append([n,*scores])
 print(n,*np.round(scores,3),flush=True)
a=np.array(data)
for start,end in [(359,405),(406,431)]:
 b=a[(a[:,0]>=start)&(a[:,0]<=end)]
 print(start,end,len(b), np.round(b.mean(axis=0)[1:],4))
