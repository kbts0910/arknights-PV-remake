from pathlib import Path
import numpy as np,cv2 as c,json
p=Path('edge')
p.mkdir(exist_ok=True)
a=json.load(open('v3/scene.json'))['layers']
vs=[c.VideoCapture(s) for s in ['../A Necessary Message.mp4','v3/Snowfield_01.mp4']]
def layer(n):return next(l for l in a if l['name'].startswith('A02_') and l['keys'][0][0]<=n<=l['keys'][-1][0])
rows=[]
for v in vs:v.set(1,56)
for n in range(56,220):
 for v in vs:v.grab()
 if n not in [65,71,75,77,81,84,87,90,93,96,99,102,106,109,112,115,118,121,124,127,131,134,137,140,143,146,149,152,156,159,162,165,168,172,174,177,181,184,187,190,193,197,199,202,206,209,212,215,218]:continue
 l=layer(n)
 _,x,y,s,_=l['keys'][0]
 x=int(x)-70;y=int(y)-68
 out=[]
 for v in vs:
  k=v.retrieve()[1]
  k=k[y:y+228,x:x+254]
  k=c.convertScaleAbs(k,alpha=1/max(.19,min(1,(n-57)/43)))
  out.append(k)
 tile=np.hstack(out)
 c.putText(tile,str(n),(3,222),0,.55,(10,10,160),1,c.LINE_AA)
 rows.append(tile)
 c.imwrite(str(p/f'd{n}.png'),tile)
for i in range(0,len(rows)-2,12):
 block=rows[i:i+12]
 while len(block)%3:block.append(block[-1])
 c.imwrite(str(p/f's{i}.jpg'),np.vstack([np.hstack(block[k:k+3]) for k in range(0,len(block),3)]),[c.IMWRITE_JPEG_QUALITY,96])
