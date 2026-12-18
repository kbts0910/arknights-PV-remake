"""Compare painted holds to the previous pass and to matched film times."""
from .angles import *
import json
def compare():
 sc=Scene([T/'layers.json'],origin=256,h=560)
 cap=c.VideoCapture(str(D/'v8/Snowfield_01.mp4'))
 cap.set(1,402)
 rows=[]; data=[]
 for n in range(402,446):
  q=frame(n);a=cap.read()[1][256:816];b=sc.render(n)
  err=[c.absdiff(q,p) for p in (a,b)]
  move=np.array([q,a,b])
  delta=np.array([c.absdiff(z,v).mean() for z,v in zip(move,last)]) if n>402 else np.zeros(3)
  last=move
  data.append([n,err[0].mean(),err[1].mean(),*delta])
  if n in CUES:
   print(n,np.round(data[-1][1:],3),flush=True)
   row=fit(np.hstack([q,a,b]),.26);c.putText(row,str(n),(5,22),0,.56,(46,57,164),1,c.LINE_AA)
   rows.append(row)
   if len(rows)==7:
    save(S/f'pressure{n}.jpg',np.vstack(rows));rows=[]
 cap.release()
 print('Elapsed frames',len(data),'Mean error and delta',np.mean(data,axis=0)[1:])
 np.savetxt(S/'proof.csv',data,fmt='%.5f',delimiter=',',header='id,old_err,err,ref_delta,old_delta,delta',comments='')
 n=434
 def pick(prefix):
  return Scene([{'layers':[o for o in sc.layers if o['name'][:3] in prefix]}],origin=256,h=560,bg=229).render(n)
 fields=[['G00','G01'],['G02','G03','G04'],['G05','G06','G07'],['G08','G09']]
 parts=[fit(pick(x),.4) for x in fields]
 save(S/'planes.jpg',np.vstack([np.hstack(parts[:2]),np.hstack(parts[2:])]))
if __name__=='__main__':compare()
