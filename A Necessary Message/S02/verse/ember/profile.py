"""Measure char profiles in units of signed distance from ignition."""
from Studio.edit import *
from S02.verse import player as ink
P=ROOT/'S02/verse/ember'
def run():
 cuts=[775,800,810,816,822,829,837,842]
 arr=[]
 for n,q in grab(cuts,False):
  ref=q[132:948]
  raw=project('S02/raven').render(n)
  a=ink.ignite(raw,n)
  save(P/f'check_{n}.jpg',np.vstack((fit(q,.47),fit(image(n),.47))))
  hole=(ink.heat()[0]<=n).astype('uint8')
  d=c.distanceTransform(1-hole,c.DIST_L2,3)-c.distanceTransform(hole,c.DIST_L2,3)
  print('f',n,'MAE',round(c.absdiff(a,ref).mean(),2),'bgr old,ref',np.round(a.mean((0,1))),np.round(ref.mean((0,1))),flush=True)
  k=np.arange(-15,15)
  ticks=np.r_[[-5000,-280,-140,-70,-36,-24],k,[15,20,30,40,60,90,125,200,300,5000]]
  bins=np.digitize(d.ravel(),ticks)
  freq=np.bincount(bins,minlength=len(ticks)+1)
  tab=np.array([np.bincount(bins,u.ravel(),minlength=len(freq)) for pic in [a,ref] for u in c.split(pic)])
  arr.append(np.column_stack((freq,tab.T)))
 t=np.sum(arr,axis=0)
 for r,j in zip(t[1:-1],ticks[:-1]):
  if r[0]:print(int(j),int(r[0]),list(map(int,np.round(r[1:]/r[0]))),flush=True)
if __name__=='__main__':run()
