from .step import *
sys.path.insert(0,str(D))
import composite as p
def check():
 old=c.VideoCapture(str(D/'v8/Snowfield_01.mp4'));old.set(1,224)
 nextn=224
 rows=[];values=[]
 for i,(n,ref) in enumerate(grab(TIMES)):
  while nextn<n:old.grab();nextn+=1
  a=old.read()[1][256:816];nextn=n+1
  b=p.roll(n)
  x,y=pivot(n)
  box=np.s_[y-23:y+232,x-119:x+119]
  foot=np.s_[y+163:y+212,x-29:x+64]
  err=[c.absdiff(ref[box],k[box]).mean() for k in [a,b]]
  coverage=[(k[foot][:,:,1]<125).mean()*100 for k in [ref,a,b]]
  values.append([n,*err,*coverage])
  print(n,np.round(values[-1][1:],2),flush=True)
  preview=np.hstack([ref[box],a[box],b[box]])
  c.putText(preview,str(n),(5,28),0,.58,(20,43,172),1,c.LINE_AA)
  rows.append(preview)
  if len(rows)==8 or n==349:
   if len(rows)%2:rows.append(rows[-1])
   save(U/f'proof_{n}.jpg',np.vstack([np.hstack(rows[j:j+2]) for j in range(0,len(rows),2)]))
   rows=[]
 save(U/'handover.jpg',np.vstack([ref,b]))
 stats=np.array(values)
 np.savetxt(U/'proof.csv',stats,header='id,V8_error,V9_error,heel_ref,heel_V8,heel_V9',comments='',delimiter=',',fmt='%.6f')
 print('All',np.mean(stats,0),'Last',np.mean(stats[stats[:,0]>=299],0))
if __name__=='__main__':check()
