"""Evaluate world-space stance and screen-space registration on both encoded versions."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,'../.tools')
import cv2 as cv
cv.setNumThreads(3)
for name in ['A04','B04']:
 d=np.loadtxt('stride/'+name+'.csv',delimiter=',',skiprows=1)
 drift=[]
 for s in [0,1]:
  x=d[d[:,1]==s]
  ok=(x[1:,8]>0)&(x[:-1,8]>0)
  drift+=list(np.linalg.norm(np.diff(x[:,6:8],axis=0),axis=1)[ok])
 print(name,'pairs',len(drift),'max world drift',max(drift))
 assert max(drift)<.02
vs=[cv.VideoCapture(f) for f in ['../A Necessary Message.mp4','v1/Snowfield_01.mp4','Snowfield_01.mp4']]
for v in vs:v.set(1,94)
sets=[[],[]]
frames=[]
def center(im):
 # registration using collar / upper torso only, without the spread of the cloak
 z=(163.-im.astype('float32')).clip(0,99)
 m=cv.moments(z)
 return m['m10']/max(m['m00'],1)
for n in range(94,351):
 for v in vs:assert v.grab()
 b=n>=231
 if 218<n<231:continue
 d=n-(230 if b else 80)
 x,y=(1034.8+1.675*d,202.8-.538*d) if b else (1862.-3.052*d+.00342*d*d,96.7+.468*d)
 x,y=round(x),round(y)+256
 w,h=(32,53) if b else (20,35)
 ims=[cv.cvtColor(v.retrieve()[1][y-6:y+h,x-w:x+w],cv.COLOR_BGR2GRAY) for v in vs]
 ref=ims[0].astype(float)
 cen=[center(i)+x-w for i in ims]
 mae=[np.abs(x-ref).mean() for x in ims[1:]]
 sets[int(b)].append([n]+cen+mae)
 if n in [104,150,208,238,257,266,292,332,345]:
  shots=[cv.resize(v.retrieve()[1][256:816],(576,168),interpolation=cv.INTER_AREA) for v in vs]
  frames.append(np.hstack([shots[0],shots[2]]))
for seq in sets:
 k=np.array(seq)
 np.savetxt("review/centres_%d.csv"%k[0,0],k,delimiter=",",fmt="%.4f")
 print("largest two left changes",[(int(k[i,0]),round(float(k[i+1,3]-k[i,3]),3)) for i in np.argsort(np.diff(k[:,3]))[:2]])
 print('frames',k[0,0],k[-1,0])
 print('registration mean absolute offset, old and new',np.abs(k[:,2:4]-k[:,1:2]).mean(0))
 print('collar brightness MAE',k[:,4:].mean(0))
 print('RMS acceleration, original old new',np.mean(np.diff(k[:,1:4],n=2,axis=0)**2,axis=0)**.5)
 print('reversals >1 px, original old new',((1 if k[0,0]<140 else -1)*np.diff(k[:,1:4],axis=0)>1).sum(0))
cv.imwrite('review/registration.jpg',np.vstack(frames))
