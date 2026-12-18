from pathlib import Path
import numpy as np,cv2 as c,sys,datetime
D=Path('Session08')
v=c.VideoCapture("A Necessary Message.mp4")
N=int(v.get(7))
out=[]; prev=None;log=[]
c.setNumThreads(4)
for n in range(N):
 if not v.grab():break
 q=v.retrieve()[1]
 a=c.resize(q,(288,162),interpolation=c.INTER_AREA)
 diff=np.abs(a.astype('float32')-prev) if prev is not None else 0*a
 prev=a.astype('float32')
 log.append([n,np.mean(diff),np.mean(a),np.std(a),np.percentile(diff,98),np.mean(a[:25]),np.mean(a[137:])])
 if n%25==0:
  if n<=1900: pass
  sm=c.resize(q[256:816],(350,102),interpolation=c.INTER_AREA)
  sm=c.copyMakeBorder(sm,0,20,0,0,c.BORDER_CONSTANT,value=(14,19,20))
  c.putText(sm,'%d       F%d'%(n//25,n),(5,117),0,.47,(194,205,201),1,c.LINE_AA)
  out.append(sm)
 if len(out)==40 or n==N-1:
  while len(out)%4:out.append(np.zeros_like(out[-1]))
  c.imwrite(str(D/f'plan{n//1000}.jpg'),np.vstack([np.hstack(out[i:i+4]) for i in range(0,len(out),4)]),[c.IMWRITE_JPEG_QUALITY,91])
  print(n,flush=True)
  out=[]
np.savetxt(str(D/'trace.csv'),np.array(log),fmt='%.3f',delimiter=',')
