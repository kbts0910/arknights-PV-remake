"""Compare silhouettes on a diagnostic light table, independent of the user-facing edit."""
from .fitting import *
def debug(frames,pose_at,output):
 out=[]
 for n in frames:
  p=pose_at(n)
  a=mask(n).astype(bool)
  b=solvevis(p)[0].astype(bool)
  full=sample(n)[:,X0:X0+WID].copy()
  delta=c.convertScaleAbs(full,alpha=.55)
  delta[a&~b]=[76,76,250];delta[b&~a]=[222,190,26]
  c.putText(delta,str(n),(3,50),0,1.42,(241,234,222),3)
  out.append(fit(delta,.46))
 save(Q/(output+'.jpg'),np.vstack([np.hstack(out[i:i+3]) for i in range(0,len(out),3)]))
if __name__=='__main__':
 ns=sorted(int(p.stem[1:]) for p in DIR.glob('p*.npy'))
 debug(ns[:12],lambda n:np.load(DIR/f'p{n}.npy'),'match')
