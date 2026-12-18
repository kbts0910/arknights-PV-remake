"""Calibration of the sleeve against the old camera and new cels.
Run from A Necessary Message with python -m S01.glaze.hem."""
from .angles import *
sys.path.insert(0,str(D))
import composite as comp
def check():
 v=c.VideoCapture(str(D/'v8/Snowfield_01.mp4'))
 v.set(1,446)
 rows=[];data=[];last=None
 for n,q in grab(range(446,500)):
  a=v.read()[1][256:816];b=comp.roll(n)
  delta=[0.]*3 if last is None else [c.absdiff(r,p).mean() for r,p in zip(last,[q,a,b])]
  last=[q,a,b]
  values=[n]
  for x,y in [(0,925),(925,1370),(1370,1920)]:
   values.extend([c.absdiff(q[:,x:y],p[:,x:y]).mean() for p in [a,b]])
  data.append(values+delta)
  if n in cape.locks:
   print(n,np.round(data[-1][1:],2),flush=True)
   parts=[i[:,:1100] for i in [q,a,b]]
   row=fit(np.hstack(parts),.385)
   c.putText(row,str(n),(7,27),0,.65,(41,57,201),1,c.LINE_AA)
   rows.append(row)
   if len(rows)==6:
    save(S/f'sleeves_{n}.jpg',np.vstack(rows))
    rows=[]
   if n in (452,456,468,474,487,499):
    save(S/f'flap_{n}.jpg',np.vstack([q,b]))
 v.release()
 print('F446..499',np.mean(data,axis=0).round(3))
 np.savetxt(S/'hem.csv',data,delimiter=',',fmt='%.5f',header='id,left8,left9,mid8,mid9,right8,right9,source_motion,old_motion,motion',comments='')
if __name__=='__main__':check()
