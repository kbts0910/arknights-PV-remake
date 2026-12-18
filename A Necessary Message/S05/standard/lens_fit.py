"""Chromatic bias, pupil opening and sphere of confusion estimates."""
from light import *
def fit_lens():
 sc=Scene([D/'illumination.json'],origin=0,h=1080)
 rows=[]
 for n,b in grab(range(1716,1726),False):
  a=sc.render(n)
  models=[]
  for l,t,r,f in [(417,146,900,615),(488,160,844,399),(520,378,856,615),(28,141,1850,445),(20,151,369,679),(944,149,1885,675)]:
   roi=np.s_[t:f,l:r]
   ref=b[roi][:,:,1].copy();src=a[roi][:,:,1].copy()
   guess=np.float32([[1,0,0],[0,1,0]])
   try:e,M=c.findTransformECC(ref,src,guess,c.MOTION_TRANSLATION,(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,12,1e-5),None,5)
   except Exception:e=0.;M=guess
   m=np.r_[M[:,2],e,ref.mean()-src.mean(),ref.std()/src.std(),c.absdiff(ref,src).mean()]
   models.extend(m)
  rows.append([n,*models]);print(n,np.round(np.reshape(models,(-1,6)),3),flush=True)
 np.savetxt(R/'lens.csv',rows,delimiter=',',fmt='%.6f')
if __name__=='__main__':fit_lens()
