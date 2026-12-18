"""Small amber and vermilion reflections caught in the defocused letters."""
from .printer import *
BLOOM=INK/'gold';BLOOM.mkdir(exist_ok=True)
def flare(n,a,q,red):
 # One sample per four pixels, broad glints cut by a wider softened stop.
 # The light follows the out-of-focus stroke across each engraving.
 def lens(p):return c.resize(p,(p.shape[1]//4,p.shape[0]//4),interpolation=c.INTER_AREA)
 d=q-a
 if red:
  m=(q[:,:,2]-q[:,:,1]>50.)&(q[:,:,2]>94.)
  if n>=4884:m|=(q[:,:,2]>52.)&(q[:,:,2]-q[:,:,1]>30.)
 else:m=(q[:,:,1]>154.)&(q[:,:,0]>112.)
 active=c.dilate(lens(m.astype('float32')),np.ones((13,13),'uint8'))
 # Sample a warm pigment over high key type, translucent light in the
 # shadows. Keep the broad field from shifting the sky and lamp colours.
 base=lens(a);delta=lens(d)
 gate=ease(active,.015,.25)
 amber=np.float32([55.,143.,255.]) if not red else np.float32([43.,55.,194.])
 ray=amber-base
 strength=(delta*ray).sum(-1)/np.maximum(8.,(ray*ray).sum(-1))
 strength=unit(strength)*ease((ray*delta).sum(-1),157.,1250.)
 w=c.GaussianBlur(strength*gate,(0,0),.94)
 # The filament is broad and nearly invisible in fully focused lettering.
 w=unit(w*1.24*ease(w,.012,.064))
 illum=rgba(u8(255.*w),amber)
 return illum
def generate(start=4811,end=4886):
 sc=setup_scene(('clouds','masonry','traveller','light','set_4811','set_4858'))
 st=Stack(D,start,end-1);stats=[]
 for n in range(start,end):
  if n in (4834,4859,4883):continue
  base=sc.render(n)
  q=frame(n)
  prev=c.absdiff(q,base)
  for label,red,(x,y,r,b) in regions(n):
   r=x+4*((r-x)//4);b=y+4*((b-y)//4)
   roi=np.s_[y:b,x:r]
   light=flare(n,base[roi].astype('float32'),q[roi].astype('float32'),red)
   if label=='Seal' and red:
    cage=ornament(n)
    light[:,:,3]*=c.resize(cage.astype('uint8'),(light.shape[1],light.shape[0]),interpolation=c.INTER_NEAREST)
   if light[:,:,3].max()<7:continue
   light[:3,:,3]=0;light[-3:,:,3]=0
   light[:,:3,3]=0;light[:,-3:,3]=0
   card,l,t=crop(light,light[:,:,3])
   dx,dy=x+l*4+1.5,y+t*4+1.5
   draw(base,card,[dx,dy-124.,4.,1.,0.])
   path=save(BLOOM/f'{label}_{n}.png',card)
   st.still(f'Burnish_{label}_{n}',path,34.,n,n if n==4884 else repeat(n),x=dx,y=dy,s=4.)
  after=c.absdiff(q,base)
  if n%10==0:print(n,np.round([prev.mean(),after.mean()],3),flush=True)
  stats.append([n,prev.mean(),after.mean()])
  if n in (4858,4866,4877,4884):
   save(S/f'glint_{n}.jpg',np.vstack([a[30:425,520:1400] for a in [q,base]]))
 st.dump('bloom.json')
 a=np.array(stats)
 np.savetxt(S/'bloom.csv',a,fmt='%.5f',delimiter=',')
 print('Mean before and after',a[:,1:].mean(0),np.argmax(a[:,2]-a[:,1])+4811)
if __name__=='__main__':generate()
