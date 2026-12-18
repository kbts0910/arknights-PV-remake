"""The title is two editable ink shapes. Build each by temporal consensus after cancelling the dolly."""
from paint import *
def scale(n):
 # Hold actual duplicate exposures in the lettering animation.
 k=n-sum(n>=h for h in (635,660,684,709,733,757,782,806,831))
 return 1.-(k-725)*.0004
def dolly(n):
 s=scale(n)
 return np.float32([[s,0,960*(1-s)],[0,s,280*(1-s)]])
def canon():
 plates=[]
 for n,y in grab(range(703,752,3),True):
  # Each exposure contributes one binary ink-density vote, registered to a common centre.
  m=cv.warpAffine(y,dolly(n),(W,560),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
  plates.append(clip((m.astype(U)-224.5)/22.))
 support=np.mean(plates,axis=0)
 keep=np.zeros_like(support)
 for l,t,r,b in [(380,76,1532,211),(227,211,1697,473)]:
  patch=support[t:b,l:r]
  cnt,labels,cc,_=cv.connectedComponentsWithStats((patch>.37).astype('uint8'))
  valid=(cc[:,-1]>18);valid[0]=False
  mask=cv.dilate(valid[labels].astype('uint8'),np.ones((3,3),'uint8'))
  keep[t:b,l:r]=mask*clip((patch-.115)/.823)
 dump('lettering.jpg',u8(keep*255))
 return keep
def place(plan,title):
 rng=np.random.default_rng(11032)
 grain=field(rng,1,(W,560))*.76+field(rng,4,(W,560))*.45
 levels=[(620,630,11.8),(630,642,6.2),(642,651,3.),(651,660,1.65),(660,673,.98),(673,846,.33)]
 for stripe,(a,b) in enumerate([(0,211),(211,560)]):
  name=['Necessary','Message'][stripe]
  raw=np.zeros_like(title);raw[a:b]=title[a:b]
  for k,(u,v,sigma) in enumerate(levels):
   start=u if k==0 else u-2
   end=v+1 if v!=846 else v
   soft=blur(raw,sigma)
   soft=clip(soft*(1+grain*.007))
   ref=write('type_%s_%d'%(name,k),ink(soft,[251,250,250],grain))
   keys=[]
   for n in range(start,end+1):
    s=scale(n);g=float(np.interp(n,[620,627,632,639,645,650,656,661,668,671,688,708,845],[0.,.135,.292,.38,.577,.702,.789,.84,.91,.935,.98,.997,1.]))
    if k>0 and n<u+2:g*=float(clip((n-start+1)/5))
    if n>v-3 and v!=846:
     late=float(clip((end-n+1)/5))
     g=g*late/max(.01,1.-g*(1.-late))
    keys.append(at(n,960*(1-s),280*(1-s),s,g))
   plan.place('R21_%s_%03d'%(name,u),ref,28.+.1*k,keys)
if __name__=='__main__':
 plan=Plan();place(plan,canon());plan.finish('lettering')