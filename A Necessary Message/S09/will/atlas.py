"""Fuse a local artwork library in a common material plane.

A reference photograph is never a layer. Samples under captions, flame
ornaments or the signature are filled from unobstructed neighboring views.
The native atlas is a measuring aid. The delivery contains individual pieces.
"""
from veils import *
PLATE=(0,0,1920,1152)
DIMS=(1920,1152)
EXPOSURES=[3549,3552,3556,3559,3563,3568,3573,3578,3582,3585,3587,3588,3592,3598,3608,3613,3617,3618,3619,3623,3629,3634,3637,3640,3643,3646,3651]
def sampler(n,v,rect=PLATE):
 l,t,r,b=rect
 m=chain(camera(n),move(l,t))
 dims=(r-l,b-t)
 zone=occlusion(n,v)
 col=warp(v,m,dims,True,cv.INTER_CUBIC)
 valid=warp(255-zone,m,dims,True,cv.INTER_LINEAR)>251
 # An output material sampled near an aperture edge can still pick up
 # ringing. Give the inner half of the bracket priority.
 y_mat=(np.arange(t,b)[:,None]*m[1,1]+m[1,2])
 weight=fade(y_mat,132.,145.)*fade(y_mat,948.,933.)
 return col,valid*weight
def backfill(q,v,mat):
 # Only the extreme ink edges remain without a second exposure.
 inside=(v>.01)
 very=np.uint8(~inside)
 very=cv.erode(very,None,iterations=8)
 fill=cv.resize(u8(mat),(q.shape[1],q.shape[0]),interpolation=cv.INTER_CUBIC)
 q[very>0]=fill[very>0]
 mask=np.uint8(~inside)-very
 if mask.any():q=cv.inpaint(q,mask,4,cv.INPAINT_NS)
 return q
def fuser():
 # Use only the painted area here; a new paper texture is generated separately.
 upper=np.zeros((DIMS[1],DIMS[0],3),U)
 weights=np.zeros((DIMS[1],DIMS[0]),U)
 x,y=rectmap(PLATE)
 rect=(195,64,1664,1138)
 l,t,r,b=rect
 for n,v in grab(EXPOSURES):
  z,good=sampler(n,v,rect)
  z=raw(z,n)
  d=abs(n-N0)
  stationary=1./(1.+d*d*.019)
  w=U(good)*stationary
  if n<3588:w*=.55
  if n>3640:w*=fade(float(n),3655.,3640.)
  if n==N0:w*=5.1
  upper[t:b,l:r]+=U(z)*w[:,:,None]
  weights[t:b,l:r]+=w
  if n%4==0:print('fuse',n,flush=True)
 a=u8(upper/np.maximum(weights,.000001)[:,:,None])
 bad=weights<.000001
 minor=(~bad).astype(U)
 base=area(U(a)*minor[:,:,None],(120,72))
 dense=area(minor,(120,72))
 small=np.where((dense<.07)[:,:,None],U([228.,232.,242.]),base/np.maximum(.00001,dense)[:,:,None])
 a=backfill(a,minor,small)
 # Restore the slight loss of contrast introduced by the fractional reprojection.
 sharp=cv.addWeighted(a,1.27,blur(a,1.05),-.27,0.)
 quiet=fade(gray(a).astype(U),237.,170.)
 c=u8(U(a)+(U(sharp)-a)*(.74+.26*quiet[:,:,None]))
 put(QA/'registered_material.png',c)
 dump('support',u8(np.sqrt(clip(weights*.49))*255.))
 grid(c,'atlas_grid',PLATE,100,1820)
 grid(c[121:916,432:1250],'lead_grid',(432,121,1250,916),50,1110)
 grid(c[72:632,260:1610],'column_grid',(260,72,1610,632),100,1450)
 grid(c[363:1127,243:1402],'snow_grid',(243,363,1402,1127),100,1280)
 print('void inside paint',float(np.mean(bad[101:1021,330:1488])),flush=True)
@lru_cache(1)
def atlas():return load('registered_material.png')
if __name__=='__main__':fuser()
