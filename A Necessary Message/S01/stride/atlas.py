from scan import *
from pathlib import Path
folder=p/'stride'
ns=[80,87,91,99,103,112,120,125,129,135,139,144,149,154,160,163,168,180,186,193,198,203,211,216,228,234,240,244,247,250,253,256,260,266,269,273,281,284,288,294,300,304,308,312,320,324,328,332,337,340,344,348]
import json
refs={}
def box(n):
 x,y=np.loadtxt(folder/'motion.txt')[n-58,1:3].astype(int)
 w,h=(75,75) if n<224 else (105,105)
 return x-w,y-h,w,h
rows=[]
for n,im in readframes(80,351):
 if n not in ns:continue
 x,y,w,h=box(n)
 crop=c.copyMakeBorder(im,0,0,0,100,c.BORDER_REPLICATE)[y:y+h*2,x:x+w*2]
 if n<100:crop=c.convertScaleAbs(crop,alpha=43/(n-57))
 c.imwrite(str(folder/f'raw_{n}.png'),crop)
 k=c.resize(crop,(300,300),interpolation=c.INTER_CUBIC)
 for j in range(0,300,25):
  c.line(k,(0,j),(300,j),(220,175,178),1)
  c.line(k,(j,0),(j,300),(220,175,178),1)
 c.putText(k,str(n),(7,292),0,.62,(0,0,166),1,c.LINE_AA)
 rows.append(k)
 refs[n]=[int(x),int(y),w/150]
for i in range(0,len(rows),16):
 c.imwrite(str(folder/f'grid{i}.jpg'),np.vstack([np.hstack(rows[k:k+4]) for k in range(i,min(len(rows),i+16),4)]))
(folder/'coords.json').write_text(json.dumps(refs))
