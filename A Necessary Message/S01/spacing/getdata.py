import cv2 as c,numpy as np,sys
from pathlib import Path
D=Path(__file__).resolve().parent
c.setNumThreads(2)
times=[75,77,81,84,87,90,93,96,99,102,106,109,112,115,118,121,124,127,131,134,137,140,143,146,149,152,156,159,162,165,168,172,174,177,181,184,187,190,193,197,199,202,206,209,212,215,218,231,234,237,240,243,246,249,252,256,259,262,265,268,271,274,277,281,284,287,290,294,296,299,302,306,309,312,315,319,321,324,328,335,340,347]
if __name__=='__main__':
 vs=[c.VideoCapture(str(D.parent/path)) for path in ['../A Necessary Message.mp4','v3/Snowfield_01.mp4']]
 for v in vs:v.set(1,times[0])
 strips=[[],[]]
 for n in range(times[0],times[-1]+1):
  for v in vs:v.grab()
  if n not in times:continue
  A=n<220
  imgs=[]
  for v in vs:
   im=c.cvtColor(v.retrieve()[1][256:816],c.COLOR_BGR2GRAY)
   if n<100:im=c.convertScaleAbs(im,alpha=43/(n-57))
   imgs.append(im)
  X=1340 if A else 300
  data=np.stack([im[:348,X:] for im in imgs])
  np.save(D/(str(n)+'.npy'),data)
  if n in [90,102,118,137,152,165,190,212,231,252,277,296,312,324]:
   row=[]
   for q in data:
    if A:out=q[:280]
    else:out=np.hstack([q[:,70:280],q[:,640:1000],q[:,1140:1550]])
    row.append(out)
   z=np.hstack(row)
   if not A:z=c.resize(z,(1358,241),interpolation=c.INTER_AREA)
   c.putText(z,str(n),(4,31),0,.84,0,2)
   strips[int(not A)].append(z)
 for i,k in enumerate(strips):c.imwrite(str(D/f'view{i}.jpg'),np.vstack(k),[c.IMWRITE_JPEG_QUALITY,90])
