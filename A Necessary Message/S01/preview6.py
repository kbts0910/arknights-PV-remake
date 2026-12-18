from composite import roll
from coat import shot
import numpy as np,cv2 as cv
from pathlib import Path
D=Path('fringe')
ref=np.load(D/'ref.npy')
old=np.load(D/'old.npy')
times=shot.TIMES[14:]
def preview():
 new=[]
 for n in times:
  im=roll(n)
  new.append(im[:,840:1600])
 new=np.stack(new)
 np.save(D/'temp.npy',new)
 for i in range(0,len(new),6):
  rows=[]
  for j in range(i,min(len(new),i+6)):
   a=np.hstack([p[j,:,80:540] for p in (ref,new)])
   b=cv.resize(a,(626,381),interpolation=cv.INTER_AREA)
   cv.putText(b,str(times[j]),(4,25),0,.7,(46,102,221),2,cv.LINE_AA)
   rows.append(b)
  if len(rows)%2:rows.append(rows[-1])
  cv.imwrite(str(D/f'after{i}.jpg'),np.vstack([np.hstack(rows[k:k+2]) for k in range(0,len(rows),2)]),[cv.IMWRITE_JPEG_QUALITY,95])
 score=lambda a:np.mean(np.abs(a[:,10:550,180:563,1].astype(float)-ref[:,10:550,180:563,1]),(1,2))
 print(np.c_[times,score(old),score(new)].round(2))
if __name__=='__main__':preview()