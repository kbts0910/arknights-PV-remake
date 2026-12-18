"""Construct a seamless, high-resolution near set. Use a soft camera
aperture during exposure fusion. Discard the white and carbon inks and
condition hand-colour recovery at the very top of the frame separately.
"""
from scan import *
EXPOSURES=sorted(set(PAN_KEYS+[4331,4336,4348,4359,4364,4376,4377]))
def edge_ramp():
 u=np.minimum(np.arange(W),W-1-np.arange(W))[None,:]
 v=np.minimum(np.arange(H),H-1-np.arange(H))[:,None]
 return U(.012+.988*fade(np.minimum(u,v),1.,61.))
def light(n,v,stock0,aperture):
 mask=exclude_near(min(n,4375))
 luma=gray(v)
 diff=cv.absdiff(gray(stock0),luma)
 ok=np.uint8(mask==0)
 # Supplemental coverage at the raised glove. Black press and dark
 # fibres on the glove must not be mistaken for each other.
 white=np.uint8(luma>83)
 white[:202,568:1150]=np.uint8(luma[:202,568:1150]>45)
 white[:,1124:1360]*=np.uint8(luma[:,1124:1360]>71)
 white[:760,:480]=0
 white[261:613,1232:]=0
 white[145:671,508:1210]*=np.uint8(luma[145:671,508:1210]>123)
 white=cv.erode(white,None,iterations=3)
 aperture0=cv.distanceTransform(ok,cv.DIST_L2,3)
 first=U(ok)*(.012+.988*fade(aperture0,0.,59.))
 energy=1./(1.+np.square(U(diff)/26.))
 extra=U(white)*(.18*energy+.004)
 extra[:119]=U(white[:119])*.2
 wt=np.maximum(first*(.28+.72*energy),extra)*aperture
 if n in (4376,4377):wt*=.43 if n==4376 else .092
 return wt
def blend():
 w,h=PAN_SIZE
 total=np.zeros((h,w,3),U);cnt=np.zeros((h,w),U)
 aperture=edge_ramp()
 rough=stock()
 for n,v in grab(EXPOSURES):
  m=local('A',n)
  x,y=np.rint(-m[:,2]).astype(int)
  rect=(x,y,x+1920,y+1080);idx=box(rect)
  if n>=4376:
   # Last exposed pixels are the tip of blue hair over the pale right
   # sheet. The incoming paper is approximately neutral at that point.
   alpha=.106 if n==4376 else .524
   v=u8((U(v)-U([240.,242.,248.])*alpha)/(1.-alpha))
  weight=light(n,v,rough[idx],aperture)
  if n>=4376:weight[:,:1770]=0.
  mat=localize(v,m,rect)
  wt=localize(weight,m,rect,cv.INTER_LINEAR)
  total[idx]+=U(mat)*wt[:,:,None]
  cnt[idx]+=wt
  if n%5==0:print('illuminate',n,flush=True)
 plate=u8(total/np.maximum(cnt,.000001)[:,:,None])
 return plate,cnt
def extend(im,weights):
 valid=weights>.000001
 base=nearest(im,valid)
 # Suppress traces of nearest-colour expansion in sparsely seen slivers.
 edge=np.uint8((~valid)&(cv.dilate(np.uint8(valid),None,iterations=13)>0))
 base=cv.inpaint(base,edge,5,cv.INPAINT_NS)
 rough=stock()
 z=U(base)
 strength=cv.dilate(U(~valid),None,iterations=1)*.75
 strength=blur(strength,2.2)
 z+=strength[:,:,None]*(U(blur(base,4.5))-z)
 # Smooth only the off-camera extension. The surface remains sharp.
 soft0=fade(soft(U(valid),5.5),.01,.81)
 z+=(1.-soft0)[:,:,None]*(soft(U(base),18.)-z)
 return u8(z)
def make():
 a,w=blend()
 plate=extend(a,w)
 stage=cv.addWeighted(plate,1.2,blur(plate,1.14),-.2,0.)
 put(QA/'pan_print.png',stage)
 put(QA/'pan_weight.png',u8(clip(w)*255.))
 dump('prepared',stage)
 grid(stage,'prepared_grid',(0,0,*PAN_SIZE),100,2130)
 grid(stage[:1190,:1580],'prepared_left',(0,0,1580,1190),100,1560)
 grid(stage[:,1040:],'prepared_right',(1040,0,*PAN_SIZE),100,1700)
 print('known',float(np.mean(w>.000001)))
@lru_cache(1)
def canvas_a():return load('pan_print.png')
if __name__=='__main__':make()
