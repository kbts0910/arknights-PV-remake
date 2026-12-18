from pathlib import Path
import sys, json
import cv2 as c
import numpy as np
sys.path.insert(0,'spacing')
from measure import measure,times
from adjust4 import motion
c.setNumThreads(3)
v=c.VideoCapture('Snowfield_01.mp4')
assert v.isOpened()
v.set(1,75)
stats=[];sword=[];b=[];images=[]
for n in range(75,348):
 assert v.grab()
 if n not in times:continue
 raw=v.retrieve()[1]
 new=c.cvtColor(raw[256:604,1340 if n<222 else 300:],c.COLOR_BGR2GRAY)
 if n<100:new=c.convertScaleAbs(new,alpha=43/(n-57))
 old=np.load('spacing/%d.npy'%n)
 gr=[old[0],old[1],new]
 m=np.asarray([measure(x,n) for x in gr]) if n>=93 else None
 if n<222:
  if n>=93 and n<=218:
   stats.append([n,*(m[:,3]-m[:,0])])
  if n>=81 and n<=152:
   x,y=motion(n)
   xx,yy=round(x-1340),round(y)
   Y,X=np.mgrid[:348,:580];X-=xx;Y-=yy
   centre=abs(X+.41*Y)<5.5
   # darkest evidence along the axis above guard, across blade, or at ends of guard
   vals=[]
   for z in gr:
    blade=[np.min(z[(Y==j)&centre]) for j in range(4,51)]
    grip=[np.min(z[(Y==j)&centre]) for j in range(-22,-4)]
    side=(abs(Y-.4*X)<4)&(abs(X)>4)&(abs(X)<10)
    vals.extend([np.mean(np.array(blade)<185),np.mean(np.array(grip)<185),np.mean(z[side]<193)])
   sword.append([n]+vals)
  if n in [90,93,102,106,118,140,152,177]:
   row=np.hstack([a[:269] for a in gr]);images.append(row)
 elif 247<=n<=321:
  x=round(1034.8+1.675*(n-230))-300;y=round(202.8-.538*(n-230))
  vals=[]
  for z in gr:
   actor=z[y-39:y+135,x-96:x+63]
   lower=actor[140:168,59:137]
   vals.extend([(actor<120).mean(),(lower<120).mean(),(lower<65).mean(),np.mean(abs(np.diff(actor.astype('float32'),axis=1)))])
  b.append([n]+vals)
stats=np.array(stats);sword=np.array(sword);b=np.array(b)
print('reference / v3 / v4')
for i,j in [(93,118),(118,151),(151,218),(93,219)]:
 x=stats[(stats[:,0]>=i)&(stats[:,0]<j),1:]
 print(i,j-1,'gap',np.nanmedian(x,axis=0).round(2),'MAE',np.nanmean(abs(x-x[:,:1]),0).round(2))
print('blade grip guard',np.mean(sword[:,1:],axis=0).reshape(3,3).round(3))
print('figure, lower, heel, edge',np.mean(b[:,1:],axis=0).reshape(3,4).round(3))
for key,a in zip(['spacing','guard','bleed'],[stats,sword,b]):np.savetxt('review/'+key+'4.csv',a,delimiter=',',fmt='%.4f')
c.imwrite('review/tree4.jpg',np.vstack(images),[c.IMWRITE_JPEG_QUALITY,96])
