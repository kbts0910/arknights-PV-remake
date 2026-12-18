from scan import *
import shutil
D=p/'stride'
D.mkdir(exist_ok=True)
(p/'v1').mkdir(exist_ok=True)
for f in ['composite.py','scene.json','full.json','prepare.py','Snowfield.blend','Snowfield_01.mp4','extend.py','build_scene.py','README.md']:
 if not (p/'v1'/f).exists():shutil.copy2(p/f,p/'v1'/f)
def approx(n):
 if n<222:
  return round(np.interp(n,[57,100,142,170,200,224],[1928,1796,1677,1600,1540,1475])),int(152+.47*(n-142))
 return round(np.interp(n,[225,260,300,350],[1017,1075,1140,1225])),int(244-.43*(n-225))
prev=None
strips=[[],[]]
vals=[]
for n,im in readframes(58,365):
 x,y=approx(n)
 k=c.copyMakeBorder(im,40,0,0,230,c.BORDER_REPLICATE)[y-80:y+160,x-134:x+134].copy()
 if n<99:k=c.convertScaleAbs(k,alpha=min(4.8,43/max(1,n-57)))
 if n==58 or n==222:prev=k
 mv=c.absdiff(k,prev).mean()
 prev=k
 vals.append((n,x,y,mv))
 if n in [60,70,80,90] or (n>85 and mv>(2 if n<225 else 3)):
  if n<225:k=k[49:191,63:205]
  else:k=k[8:222,27:241]
  k=c.resize(k,(176,176))
  c.putText(k,str(n),(3,170),c.FONT_HERSHEY_SIMPLEX,.46,(0,20,180),1,c.LINE_AA)
  strips[n>224].append(k)
np.savetxt(D/'motion.txt',vals,fmt='%.2f')
for i,row in enumerate(strips):
 row=row[::1 if len(row)<84 else 2]
 print(i,len(row))
 while len(row)%8:row.append(row[-1])
 c.imwrite(str(D/f'poses{i}.jpg'),np.vstack([np.hstack(row[i:i+8]) for i in range(0,len(row),8)]),[c.IMWRITE_JPEG_QUALITY,90])
