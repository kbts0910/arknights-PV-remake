"""Transmittance and brush boundaries shared by the figure and the crows."""
from paint import *
def window(shape,pts,edge):
 z=np.zeros(shape,np.uint8)
 if isinstance(pts,str):
  pts=[tuple(map(float,q.split(','))) for q in pts.split()]
 t=np.rint(pts).astype('int32')
 cv.fillPoly(z,[t],255,cv.LINE_AA)
 return blur(z.astype(U)/255,edge)
def unmix(im,bg,matte,inlay=0.0,lo=6.,hi=51.,gamma=.84):
 # Given a locally flat estimate of the backing and a support drawing,
 # solve the ink colour in premultiplied form. Bright paper becomes transparent.
 t=im.astype(U)
 if np.isscalar(bg):bg=np.float32([bg+2,bg,bg-2])
 bg=np.broadcast_to(bg,t.shape).astype(U)
 d=bg[:,:,1]-t[:,:,1]
 dense=maskfade(d,lo,hi)**gamma
 value=clip((d-lo)/np.maximum(bg[:,:,1]-14,60))
 a=clip(np.maximum(value*1.09,.68*dense+.28*value)+inlay)
 a*=matte
 bright=maskfade(d,max(1.,lo-3.),lo+9.)
 col=bg+(t-bg)/np.maximum(.17,(a/np.maximum(matte,.01)))[:,:,None]
 return rgba(np.clip(col,0,246),a*bright)
def clearbars(v,n,y):
 v=v.copy()
 t,b=bounds(n)
 v[:max(0,t-y-TOP+1)]=255
 if b-y-TOP<v.shape[0]:v[max(b-y-TOP,0):]=255
 return v
