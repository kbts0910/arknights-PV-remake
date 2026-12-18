"""Two independent projections. The first ink drawings precede the coloured model."""
from .patina import *
def ink(n):
 x=557;w=634;h=726
 b,g,r=c.split(sample(n)[:h,x:x+w].astype(np.float32))
 y,X=np.mgrid[:h,x:x+w].astype('float32')
 # Dry black stroke on the old engraving. Use only its shape, within the
 # envelope swept out by the two legs. Re-ink it from a four-stop wash.
 v=np.zeros((h,w),np.uint8)
 for side,p in enumerate(feet(n)):
  im,_,_=cast(model(bool(side)),p,1,(x,0,w,h))
  v|=im[:,:,3]
 nearby=c.dilate(v,c.getStructuringElement(c.MORPH_RECT,(117,142)))
 legs=(g>15)&(g<55)&(r<54)&(b>24)&(b<68)&(b>=g+1)&(b<=g+13)&(r<=g+7)&(r>=g-5)
 if n>=2400:legs|=(b-g>7)&(b>32)&(b<84)&(g<54)&(r<58)
 region=legs&(nearby!=0)
 a=region.astype('uint8')
 count,idx,stats,cent=c.connectedComponentsWithStats(a)
 keep=(stats[:,4]>=26).astype('uint8')
 keep[0]=0
 core=keep[idx]
 near=c.dilate(core,np.ones((13,13),'uint8'))
 trim=(near&a)
 gain=c.morphologyEx(trim,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(4,5)))
 # Retain the small, isolated flicks at the brush tips.
 a=np.maximum(trim.astype('float32'),gain.astype('float32')*.92)
 strength=diffused((nearby>0).astype('float32'),7.)
 if n==2394:
  a*=unit((y-224.)/54.)*unit((830.-X)/41.)
 if n==2395:
  a*=unit((y-63.)/62.)*unit((559.-y)/61.+.5*unit((820.-X)/83.))
 a=diffused(a,.41)*strength
 col=np.empty((h,w,3),'float32')
 h0=np.interp(y,[0,98,157,235,379,514,615],[51,56,41,32,35,40,31]).astype('float32')
 col[:,:,0]=h0;col[:,:,1]=h0*.76+2.;col[:,:,2]=h0*.75+2.6
 col+=(np.sin(.16*X+.64*y)+np.cos(.27*y-.3*X))[:,:,None]*.64
 img=u8(np.dstack((col,255.*a)))
 img[img[:,:,3]==0]=0
 return img,x,0
def record():
 s=Stack(OUTPUT,2394,2481)
 partial='partial' in sys.argv
 for n in range(2394,2482):
  if step(n)==step(n-1):continue
  if n<=2402:
   a,x,y=ink(n)
   s.still('Underprint_%i'%n,a,51,n,n,x=x,y=y,alpha=interp(n,2394,.93,2397,1.,2400,.99,2401,.63,2402,.21))
  if n<2399:continue
  pose0=feet(n)
  for i,j in enumerate(np.argsort(pose0[:,2])):
   tag=('R_' if j else 'L_')+str(n)
   path=OUTPUT/(tag+'.png')
   box=Q/(tag+'.txt')
   if partial and box.exists() and path.exists():
    x,y=map(int,box.read_text().split())
    a=path
   else:
    a,x,y=boot(n,int(j))
    box.write_text(f'{x} {y}')
   alpha=interp(n,2399,.17,2400,.43,2401,1.,2402,1.)
   s.still(tag,a,52+i,n,n+int(step(n)==step(n+1)),x=x,y=y,alpha=alpha)
  if n%4==0:print('L+R',n,flush=True)
 s.dump()
 print(len(s.layers),'boot exposures ready',flush=True)
if __name__=='__main__':record()
