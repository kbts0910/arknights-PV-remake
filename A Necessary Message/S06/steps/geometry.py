"""Export the same world-space geometry and perspective lens used by the compositor."""
from .patina import *
def export():
 time=np.array([n for n in range(2394,2482) if step(n)!=step(n-1)],np.int32)
 out=dict(frames=time,cam=np.array([camera(n) for n in time],np.float32)*.001,
          plane=np.float32(-PLANE*.001),lens=np.array((F,CX,CY,level)),
          marks=np.array(rig()['marks'],np.float32)*.001)
 for j,name in enumerate('LR'):
  m=model(bool(j),True)
  # Store each drawing of the physical model in metres. Pose once, then
  # use the very same vertices in the editor and the coloured pass.
  a=np.stack([deform(m,feet(n)[j])+camera(n) for n in time])
  orig=m.P
  out[name+'_points']=(a*.001).astype('float32')
  out[name+'_last']=(orig*.001).astype('float32')
  out[name+'_faces']=m.T
  out[name+'_colour']=np.clip(enamel(m,2430)[:,::-1]/255.,0.,1.).astype('float32')
  out[name+'_ankle']=m.W.astype('float32')
  out[name+'_parts']=np.array([f'{v}|{l}|{r}' for v,l,r in m.parts])
  out[name+'_stance']=np.array([mode(n)[j] for n in time])
  print(name,'positions',a.shape,'triangles',m.T.shape,'stamps',len(time),flush=True)
 np.savez(D/'animation.npz',**out)
if __name__=='__main__':export()
