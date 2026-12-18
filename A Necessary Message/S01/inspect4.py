from composite import *
import sys
sys.path.insert(0,str(D/'spacing'))
from measure import measure
chk=[65,77,87,93,102,106,109,118,131,143,152,165,174,190,209,218,235,250,260,281,295,316,324]
seq=[[],[],[]];results=[]
src=c.VideoCapture('../A Necessary Message.mp4')
src.set(1,65)
for n in range(65,325):
 src.grab()
 if n not in chk:continue
 a=src.retrieve()[1][256:816]
 b=roll(n)
 if n<222:
  x=int(np.interp(n,[65,112,175,218],[1392,1340,1200,1110]))
  for i,im in enumerate([a,b]):
   crop=im[0:310,x:,:]
   tile=np.full((310,820,3),237,np.uint8)
   tile[:,:crop.shape[1]]=crop
   if i==0:left=tile
   else:
    row=np.hstack([left,tile])
    c.putText(row,str(n),(5,303),0,.6,(0,0,140),1)
    seq[0 if n<131 else 1].append(row)
  if 93<=n<=218:
   d,e=[measure(c.cvtColor(t[:,1340:],c.COLOR_BGR2GRAY).astype('float32'),n) for t in (a,b)]
   results.append([n,d[3]-d[0],e[3]-e[0]])
 else:
  x=int(1034+1.675*(n-230))
  seq[2].append(np.hstack([z[30:385,x-151:x+146] for z in (a,b)]))
for j in (0,1):c.imwrite(f'edge/preview{j}.jpg',np.vstack(seq[j]),[c.IMWRITE_JPEG_QUALITY,92])
c.imwrite(f'edge/preview2.jpg',np.vstack(seq[2]),[c.IMWRITE_JPEG_QUALITY,94])
print(np.round(results,1))
