from Studio.source import *
from S01.steps import shot
from S01.coat import shot as cape
D=ROOT/'S01'
T=D/'glaze';T.mkdir(exist_ok=True)
S=T/'study';S.mkdir(exist_ok=True)
def motion():
 sheets=[];prev=None;stats=[]
 for n,q in grab(range(344,501)):
  g=q[:,:,1].astype('float32')
  changes=np.abs(g-prev).mean() if prev is not None else 0
  stats.append([n,changes,*q.mean((0,1)),np.mean(g<45),np.mean(g<135),np.mean(g<208)])
  if n>=400 and (changes>3 or n in (408,409,418,419,446,449,452)):
   print(n,np.round(stats[-1][1:],3),flush=True)
  if n>=346 and (changes>3 or n in (408,409,418,419,446,449,452)) and n<=465:
   v=fit(q,.245)
   c.putText(v,str(n),(4,23),0,.61,(50,50,187),1,c.LINE_AA)
   sheets.append(v)
  prev=g
 np.savetxt(S/'motion.csv',stats,delimiter=',',fmt='%.5f',header='frame,change,B,G,R,deep,interior,spill')
 for i in range(0,len(sheets),12):
  a=sheets[i:i+12]
  a.extend([np.zeros_like(a[0])]*(-len(a)%2))
  save(S/f'gates_{i}.jpg',np.vstack([np.hstack(a[j:j+2]) for j in range(0,len(a),2)]))
if __name__=='__main__':motion()
