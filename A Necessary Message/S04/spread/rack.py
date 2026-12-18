"""Background focus rack. Keep each image plane independent; no optical changes to the lettering."""
from .lens import *
from Studio.layers import state
def circle(n):
 if n<1702:return 0
 return [.43,.50,.61,.76,1.03,1.39,1.86,1.86,2.54,3.23,4.37,6.56,8.86,11.38][n-1702]
def resample(im,p,coc):
 x,y,s,alpha,r=p
 radius=coc/s
 # Low-pass first, then store the larger blur discs at a smaller sampling density.
 factor=1 if radius<1.42 else 2 if radius<3.7 else 4 if radius<8.3 else 6
 margin=(round(2.85*radius)//factor+2)*factor
 cut=im.shape[2]==4
 h,w=im.shape[:2]
 a=c.copyMakeBorder(im,margin,margin+(-h)%factor,margin,margin+(-w)%factor,c.BORDER_CONSTANT if cut else c.BORDER_REPLICATE)
 if cut:
  q=a.astype('float32')
  q[:,:,:3]*=q[:,:,3:4]/255.
 else:q=a
 # The reduction filter contributes a small fraction to the circle of confusion.
 k=np.sqrt(max(.04,radius*radius-.112*(factor*factor-1.)))
 q=soften(q,k)
 if factor>1:q=c.resize(q,(a.shape[1]//factor,a.shape[0]//factor),interpolation=c.INTER_AREA)
 if cut:
  q[:,:,:3]=q[:,:,:3]*255./np.maximum(.01,q[:,:,3:4])
  q[q[:,:,3]<.52]=0
  q=u8(q)
 d=margin-(factor-1.)*.5
 t=c.getRotationMatrix2D((0,0),r,s)
 u,v=t[:,:2]@np.array([d,d])
 return q,[x-u,y-v,s*factor,alpha,r]
def rewrite():
 data=json.loads((D/'paintings.json').read_text())
 s=Stack(D/'focus',1477,1715,0,(1920,1080))
 for obj in data['layers']:
  if not obj['name'].startswith('P_III_'):
   s.layers.append(obj)
   continue
  keys=obj['keys']
  s.layers.append(dict(obj,keys=[k for k in keys if k[0]<=1701]))
  im=read(ROOT/obj['file'])
  for n in range(1702,1716):
   if n==1709:continue
   a,p=resample(im,state(keys,n),circle(n));p[1]+=256
   m=n if n!=1708 else n+1
   name=obj['name']+f'_Lens_{n}'
   s.still(name,a,obj['z'],n,m,x=p[0],y=p[1],s=p[2],alpha=p[3],angle=p[4])
  print(obj['name'],len(s.layers),flush=True)
 s.dump()
def check():
 sc=Scene([D/q for q in ['focus/layers.json','symbols.json','aperture.json','print.json']],origin=0,h=1080)
 group=[]
 for n in [1702,1706,1708,1710,1712,1713,1714,1715]:
  target=sample(n)
  im=sc.render(n)
  print(n,float(c.absdiff(target,im)[132:948].mean()),flush=True)
  q=fit(np.hstack((target,im)),.276)
  group.append(q)
  if len(group)==4:save(R/f'focus_{n}.jpg',np.vstack(group));group=[]
if __name__=='__main__':
 if 'check' not in sys.argv:rewrite()
 check()
