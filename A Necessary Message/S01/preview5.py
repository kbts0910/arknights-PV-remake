from study5 import *
from adjust5 import beats
from composite import roll
ref=np.load(D/'study.npy')
rows=[]; feet=[]
for n in beats:
 x,y=anchor(n)
 v=roll(n)
 a=v[y-256:y-256+199,x:x+223].copy()
 row=np.hstack([ref[n-290,0],a])
 feet.append(row[119:183].copy())
 c.putText(row,str(n),(6,22),0,.58,(25,61,179),1,c.LINE_AA)
 rows.append(row)
 if n==349:c.imwrite('flurry/gust_preview.jpg',v[:380,932:1522],[c.IMWRITE_JPEG_QUALITY,96])
for i in (0,10):
 img=np.vstack([np.hstack(rows[j:j+2]) for j in range(i,i+10,2)])
 c.imwrite('flurry/test%d.jpg'%i,img,[c.IMWRITE_JPEG_QUALITY,96])
 c.imwrite('flurry/shoe%d.jpg'%i,np.vstack(feet[i:i+10]),[c.IMWRITE_JPEG_QUALITY,96])
