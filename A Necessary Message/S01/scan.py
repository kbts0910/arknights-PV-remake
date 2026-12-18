import sys,cv2 as c,numpy as np,os
from pathlib import Path
p=Path(__file__).resolve().parent
movie=p.parent/'A Necessary Message.mp4'
c.setNumThreads(4)
def readframes(a,b):
 v=c.VideoCapture(str(movie))
 v.set(c.CAP_PROP_POS_FRAMES,a)
 for n in range(a,b):
  ok,frame=v.read()
  if not ok:break
  yield n,frame[256:816]
 v.release()
if __name__=='__main__':
 s=[]
 for i,im in readframes(0,500):
  if i<45:continue
  if i in [61,100,150,180,201,207,210,212,214,216,218,220,222,225,235,255,300,326,342,348,350,352,354,356,358,360,362,364,368,405,410,415,420,425,430,435,440,445,450,455,460]:
   k=c.resize(im,(360,105))
   c.putText(k,str(i),(3,100),c.FONT_HERSHEY_SIMPLEX,.5,(100,50,255),1,c.LINE_AA)
   s.append(k)
  g=c.cvtColor(im,c.COLOR_BGR2GRAY)
  r,g1,b=im[:,:,2].astype('float32'),im[:,:,1],im[:,:,0]
  sel=np.maximum(r-g1,0)[220:340,860:1060]
  print(i,round(g.mean(),2),round(np.mean(np.sort(sel.ravel())[-500:]),2),round(g[:,0:120].mean(),1),round(g[:,1500:1800].mean(),1),round(g[:,870:1050].mean(),1))
 while len(s)%4:s.append(s[-1])
 c.imwrite(str(p/'cuts.jpg'),np.vstack([np.hstack(s[i:i+4]) for i in range(0,len(s),4)]))
