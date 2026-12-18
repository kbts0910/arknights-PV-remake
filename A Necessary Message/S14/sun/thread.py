"""Measurement of the two moving threads and the feather cut at the tail.
Only transmission profiles survive the measurement. No sky colours are used."""
from .traveller import *
def aligned():
 if (S/'figures.npy').exists():return np.load(S/'figures.npy',mmap_mode='r')
 aligned=np.array([study(n) for n in range(START,END)])
 np.save(S/'figures.npy',aligned)
 return aligned
def center(v):
 x=np.arange(len(v))
 if v.sum()<=.001:return np.nan
 return (v*x).sum()/v.sum()
def locate():
 q=aligned()
 positions=[]
 for n,p in enumerate(q,START):
  a=p[:,:,1].astype('float32')
  f=p[:,:,2].astype('float32')
  # Weak orange pixels in the feathers appear tan when the flare passes.
  fresh=ease(f,148.,42.)
  t=0.
  left=[]
  for i in range(184,201,2):
   k=f[i,53:78];r=f[i,43:51]
   dark=f[i-20,89:96]
   alpha=unit((r.mean()-k)/np.maximum(r.mean()-dark.mean(),22.))
   alpha=unit((alpha-.19)/.74)
   left.append(53.+center(alpha))
  # Clouds can match the top edge, so constrain to the centre of the collar.
  top=a[23:49,90:107]
  right=f[136:148,192:215]
  blade=192+np.percentile(np.where(right<.55*(f[134:146,215:220].mean()+f[136:148,185:190].mean()))[1],92) if right.min()<.55*(f[134:146,215:220].mean()+f[136:148,185:190].mean()) else 0.
  boot=88+center(ease(a[222,88:111],a[222,85],a[222,96])) if n>4902 and abs(a[222,85]-a[222,96])>2 else 0.
  positions.append([n,blade,boot,*left])
  if n%6==0:print(n,np.round(positions[-1][1:],1),flush=True)
 np.savetxt(S/'hem.csv',np.array(positions),fmt='%.5f',delimiter=',')
if __name__=='__main__':locate()
