"""Leave the thin battlement edge at the wall depth when the wrist is moved."""
from stage import *
FIX=D/'relief'
def separate():
 folder=place(1,'bronze')
 original=Scene([folder/'layers.json'])
 st=stack(FIX,*extent(1))
 rig=Rig(1)
 counts=0
 for n,end in takes(*extent(1)):
  # Isolate the contact strip just under the fingers, in active space.
  pts=rig.project([887,455,985,534],n)
  u,v=np.floor(pts[0]).astype(int)
  r,b=np.ceil(pts[1]).astype(int)
  u-=28;v-=38;r+=21;b+=42
  sl=np.s_[v:b,u:r]
  roof=rig.curb(n)[sl]
  line=np.argmax(roof>.5,axis=0)
  beyond=np.arange(b-v)[:,None]-line[None,:]
  shape=rig.bronze(n)[sl]
  soft=blur(shape,.65)
  cover=np.maximum(fade(beyond,-4.,-10.75),soft)
  cover[:,line==0]=1.
  cover=np.maximum(cover,fade(np.arange(r-u)[None,:],r-u-33.,r-u-15.))
  alpha=np.zeros_like(soft);held=np.zeros_like(soft)
  pigment=np.zeros((*soft.shape,3),'uint8')
  for obj,pose in original.byframe[n]:
   xx,yy,s,opacity,angle=pose
   x,y=round(xx),round(yy+124)
   assert s==1. and opacity==1. and angle==0.
   nextitem=obj
   if x<r and y<b and obj['name'].startswith(('FarMantle','FarThigh','FarGauntlet','FarLeftArm')):
    q=textures.get(obj['file'])
    l0,t0=max(x,u),max(y,v)
    r0,b0=min(x+q.shape[1],r),min(y+q.shape[0],b)
    if r0>l0 and b0>t0:
     outer=np.s_[t0-v:b0-v,l0-u:r0-u]
     inner=np.s_[t0-y:b0-y,l0-x:r0-x]
     src=q[inner]
     a=src[:,:,3].astype('float32')/255.
     lower=u8(src[:,:,3]*cover[outer])
     if np.any(lower!=src[:,:,3]):
      counts+=1
      revised=q.copy()
      revised[inner][:,:,3]=lower
      revised[revised[:,:,3]==0,:3]=0
      target=save(FIX/(obj['name']+'.png'),revised)
      nextitem=dict(obj,file=target.relative_to(ROOT).as_posix())
     lower=lower.astype('float32')/255.
     alpha[outer]+=a*(1.-alpha[outer]);held[outer]+=lower*(1.-held[outer])
     valid=a>.001
     pigment[outer][valid]=src[valid,:3]
   st.layers.append(nextitem)
  # Remove just the exposed share, preserving antialiasing on both sides.
  residual=unit((alpha-held)/np.maximum(.0001,1.-held))
  patch=cut(residual,pigment)
  if np.any(patch[:,:,3]>1):
   stamp(st,'WallLip_'+str(n),patch,39,n,end,u,v)
 st.dump()
 print('contact',counts,'paint elements,',len(st.layers)-len(original.layers),'edge masks',flush=True)
if __name__=='__main__':separate()
