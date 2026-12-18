"""Cut and colour the moving sleeve of the close-up.
The collar and free lock stay on their earlier tracks. A second gust
across the shoulder is timed independently of the cloth lattice.
"""
from .pressure import *
from .tailor import *
from Studio.layers import draw,textures
N=1480
def maps(t):
 k=cape.TIMES.index(t)-14
 cel,dx,dy,curl,lower,_=cape.POSE[k]
 wind=[t,dx,dy,curl,lower,0,1,0]
 mx,my=cape.maps(*wind[:6])
 u=X[:,:N];v=Y[:,:N]
 du=u-mx;dv=v-my
 q,r=u,v
 for i in range(4):
  q,r=u+c.remap(du,q,r,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE),v+c.remap(dv,q,r,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 return (mx,my),(q,r),wind,cel
def morph(im,q,r):
 im=im.astype('float32')
 a=im[:,:,3:]
 im[:,:,:3]*=a/255.
 new=c.remap(im,q,r,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 new[:,:,:3]*=255./np.maximum(new[:,:,3:],1.)
 return u8(new)
def mark(t,g,st):
 # Intermediate arm template. Project the dry streak separately so that
 # the open white spaces stay attached to the gust, not the upper fold.
 upper,lower=EDGE[t]
 outline=[(0,560),(1100,560),(1100,0),*upper,*reversed(lower[:-1])]
 reach=mask(outline,6.)
 apron=unit((c.dilate(reach,np.ones((39,39),np.uint8))-.03)*2.)
 wet=unit((186.-g)/41.)
 # The arm lies in front of the pale branch, the lining runs behind it.
 form=unit((reach-.215)*5.)
 form+=unit(apron-form)*wet*unit((132-g)/75.)
 breeze=mask(SPIN[t],6.) if t in SPIN else 0.
 if t in (474,487,499):
  form*=1.-.95*breeze
 elif t in SPIN:form*=1.-.55*breeze
 return form,breeze
def cut(st,t,end,pic):
 direct,inv,wind,cel=maps(t)
 # Reserve the fastener and red trim of the original body. Its own pins
 # still run through the full width. Do not extend the new cloth to hair.
 front=cape.get('separate/body_'+str(cel)).copy()
 fade=unit((X-.135*Y-696.)/38.)[:,:N]
 front=c.copyMakeBorder(front,0,0,0,N-front.shape[1],c.BORDER_REPLICATE)
 front[:,:,3]=u8(fade*front[:,:,3])
 save(T/f'Right_{cel}.png',front)
 g=pic[:,:,1].astype('float32')
 r=np.random.default_rng(2033+t)
 salt=r.standard_normal(g.shape,dtype='float32')
 rag=blur(salt,1.12)
 g=g*.862+blur(g,.77)*.138+.61*salt+.82*rag
 g=np.maximum(0.,g)
 coat,spin=mark(t,g,st)
 fall=unit((905.+.157*Y-X)/98.)
 # On entering the light the blue ink itself gets lighter, not just more
 # transparent. Infer the wet deposit from a dry white level around it.
 colour=palette(g,t,rag*1.4)
 tint=rusty(t,pic)
 colour[:,:,2]+=tint*39.
 colour[:,:,0]-=tint*8.
 # The transparency comes mainly from bristles at the very edges.
 # Folds in the interior carry a much denser pigment, with the boot
 # barely showing through during the first few exposures.
 edge=unit((g-146.)/64.)
 water=np.minimum(.895,unit((g-4.)/259.)*.14+.82*edge)
 water*=unit((217.-g)/13.)+.99*unit((g-204.)/13.)
 alpha=unit(1.-water)*unit((223.-g)/31.)
 pigment=unit((colour-222.*(1-alpha[:,:,None]))/np.maximum(1.,255.*alpha[:,:,None]))*255.
 # Match the coarse grain within the wider upper plane without a halo.
 pigment+=.49*salt[:,:,None]
 alpha*=fall*coat
 # Two overlapping, complementary zones divided along the return seam.
 x0,y0,m=DART[t]
 notch=EDGE[t][0][-1]
 part=unit((notch[1]+np.maximum(0,X-notch[0])*m+(notch[0]-X).clip(0)*.125-Y+28.)/57.)
 top=alpha*part
 back=unit((alpha-top)/np.maximum(.001,1.-top))
 for i,(label,a) in enumerate([('Train',back),('Sleeve',top)]):
  p=u8(np.dstack((pigment[:,:N],a[:,:N]*255.)))
  p=morph(p,*inv)
  p[p[:,:,3]==0]=0
  st.still(f'D09_{label}_{t}',p,37.+i,t,end-1,wind=wind)
 if t in SPIN:
  # The pass at 474 is chalk across the dark sleeve. The other dry
  # passes cut through both air and cloth. Give the dab a tapered edge.
  a=spin*unit((222.-g)/9.+coat)
  a*=unit((X-4.)/8.) if t not in (465,490) else 1.
  crop(st,f'D10_Gust_{t}',u8(np.dstack((colour,255.*a))),39.,t,end)
 print(t,cel,flush=True)
def main():
 st=Stack(T,446,499,256,(1920,560))
 times=sorted(EDGE)
 for j,(n,im) in enumerate(grab(times)):
  cut(st,n,times[j+1] if j+1<len(times) else 500,im)
 st.dump('cloth.json')
if __name__=='__main__':main()
