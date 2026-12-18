"""Build the two independently editable flanking ornaments."""
from ink import *
from veil import haze
from Studio.layers import draw
def arrival(n):
 # Registration of the first five motion-blurred impressions. Their
 # measured rotations fall from 13.69 degrees to less than one degree.
 table={4417:(-3.53,178.51,-109.52,799.95),
  4418:(1.31,59.71,-26.61,801.06),4420:(1.08,37.69,-15.14,796.31),
  4421:(1.,26.76,-9.77,795.73),4422:(1.38,20.26,-4.5,796.15)}
 if freeze(n) in table:
  dx,dy,theta,s=table[freeze(n)]
  return chain(move(1390.+dx,505.+dy),sr(s/800.,theta=theta/8.),move(-1390.,-505.))
 return mirrorpose(n)
def mask_vine(n):
 m=chain(move(-AREA[0],-AREA[1]),arrival(n),move(*LOOP[:2]))
 k=warp(repeated(),m,wh(AREA))
 margin=16 if n>4418 else 27
 support=contour(k,margin,1.38)
 return k,support
def stipple(k,n,q):
 x,y=rectmap(AREA)
 s,dx,dy=transforms()[freeze(n)]
 u=(x-dx-960.)/s
 v=(y-dy)/s
 freq=1.32
 grain=clip(.5+.28*(np.sin(u*freq+v*freq)+np.sin(u*freq-v*freq)))
 return clip(k*1.05+grain*.54*fade(k,.07,.42)-.21*fade(k,.04,.21))
def thorn(plan,n,ref,img,side_index,masks):
 # Both engravings share one base design. Grain, ink level and local
 # pressure are measured separately against each figure.
 q=side_index
 base=side(ref,q)[box(AREA)].copy()
 v=side(img,q)[box(AREA)].copy()
 k,s=masks
 support=np.maximum(s,.76*fade(k,.01,.14))
 col0=iron(n,q)
 luma=U(gray(v));original=U(gray(base))
 b,g,r=cv.split(U(v))
 ink,d=density(base,v,col0)
 ratio=fade(original-luma,1.,10.)
 # Suppress the title when fitting the black using unprinted stock.
 warm=fade(r-b,72.,128.)*fade(r-g,33.,81.)
 cover=warm if n not in FLASH else fade(luma,175.,228.)
 dense=(fade(ink,.74,.96)*ratio*fade(k,.045,.42)*fade(luma,117.,69.)*(1.-cover))
 colour=palette(v,dense,col0,(16,25),col0-U([17.,16.,17.]),col0+U([21.,28.,39.]))
 measure,contrast=density(base,v,colour)
 detail=measure*fade(measure,.029,.156)
 detail*=np.maximum(fade(k,.014,.13),fade(ratio,.22,.87)*.91)
 detail*=np.maximum(fade(luma,162.,92.),fade(k,.023,.23))
 detail*=.38+.62*np.maximum(fade(contrast,19.,90.),ratio)
 # Restore the hidden backs of each thorn from the registered stencil.
 trust=fade(contrast,9.,43.)
 trust*=1.-cover
 guide=stipple(k,n,q)
 cov=clip((detail*trust+(1.-trust)*guide)*support)
 if n<4421:cov*=.81+.19*np.maximum(fade(k,.017,.21),ratio)
 if n in FLASH:cov*=.81+.19*fade(k,.01,.15)
 # Do not lay an extra rigid copy of the motif over the dissipating
 # shadows at the cut. The diffuse edge is a separate carbon plate.
 if n>4517:cov*=.1+.9*fade(k,.04,.45)
 if q==-1:
  scope=(W-AREA[2],0,W-AREA[0],H)
  cov=cov[:,::-1];colour=colour[:,::-1]
 else:scope=AREA
 tag='C.Etch.East' if q==1 else 'C.Etch.West'
 mark(plan,tag,n,17.03+.02*q,scope,colour,cov,'halftone')
 layer_over(ref,scope,colour,cov)
def lighting(plan,n,z,v,k):
 # Keep the moving wash well clear of the active writing.
 rect=sequence(n)
 zone=places(n,rect)
 suspect=np.zeros((1080,1920),U)
 for q in (-1,1):side(suspect,q)[box(AREA)][:]=k
 bright=U(gray(v));original=U(gray(z))
 error=bright-original
 ok=np.ones_like(suspect,U)
 ok[box(rect)]=1.-zone*.85
 ink=orange(n,v,4)
 if n in FLASH:ink|=(bright>165.)&(error>19.)
 ok[ink]=0.
 ok[(suspect>.025)&(error<-5.)]=0.
 if n>4501:ok[:,:][(screen()[0]>755)&(screen()[0]<1133)]=0.
 if n>=4518:ok[:]=0.
 transfer=haze(v,z,ok,n)
 if not np.any(transfer[:,:,3]>1):return
 transfer=cv.copyMakeBorder(transfer,2,2,2,2,cv.BORDER_REPLICATE)
 tag='C.Glow.'+str(n)
 plan.expose(tag,save(tag,transfer,auto=False),12.86,n,n+1 if n+1 in HOLD else n,-15.5,-15.5,s=10.,role='lighting')
 draw(z,transfer,[-15.5,-271.5,10.,1.,0.],0)
def print0(n,z,v,p,saved):
 k=mask_vine(n)
 lighting(p,n,z,v,k[0])
 for q in (-1,1):thorn(p,n,z,v,q,k)
 if n<=4517:
  r=sequence(n)
  color,pressure=silver_flash(n,z[box(r)],v[box(r)],r,saved[0]) if n in FLASH else amber(n,z[box(r)],v[box(r)],r)
  saved[0]=pressure
  printwords(p,n,r,color,pressure)
  layer_over(z,r,color,pressure)
def paint_first(a,b,tag):
 sc=scene(['wide','air','wind']);p=Plan();saved=[None]
 for n,v in grab(samples(range(a,b+1))):
  z=sc.render(n)
  print0(n,z,v,p,saved)
  if n%3==0:print(n,np.round(cv.absdiff(z,v).mean(),3),len(p.layers),flush=True)
 p.finish(tag)
if __name__=='__main__':paint_first(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
