from S01.frost.stone import *
from Studio.layers import state
U=D/'frost'/'travel'
U.mkdir(exist_ok=True)
def pivot(n):
 ob=next(o for o in obs if o['name'] in ('B04_Collar_'+str(n),'B04_Coat_'+str(n)))
 x,y,s,*_=state(ob['keys'],n)
 return round(x+96.*s),round(y-256.)
def cards():
 data={}
 rows=[]
 for i,(n,q) in enumerate(grab(TIMES)):
  try:cx,top=pivot(n)
  except StopIteration:
   print(n,'missing')
   continue
  x0=cx-127;y0=top-28
  a=q[y0:y0+270,x0:x0+254].copy()
  g=a[:,:,1].astype('float32')
  line=a.copy()
  for y in range(20,261,20):
   line[y]=line[y]//2+[54,37,107]
   c.putText(line,str(y),(1,y),0,.34,(91,41,183),1,c.LINE_AA)
  for x in range(40,254,40):
   line[:,x]=line[:,x]//2+[87,63,64]
   c.putText(line,str(x),(x-9,256),0,.4,(128,48,146),1,c.LINE_AA)
  c.putText(line,str(n),(4,25),0,.64,(39,47,170),1,c.LINE_AA)
  data[n]=[x0,y0]
  save(U/f'body_{n}.png',a)
  rows.append(line)
  if len(rows)==15 or i==len(TIMES)-1:
   rows.extend([np.zeros_like(line)]*(-len(rows)%5))
   save(U/f'contact_{n}.jpg',np.vstack([np.hstack(rows[i:i+5]) for i in range(0,len(rows),5)]));rows=[]
 (U/'pivots.json').write_text(json.dumps(data,indent=1))
if __name__=='__main__':cards()
