"""Moving print flecks. Their diagonal motion is relative to the print."""
from paper import *
class Dot:
 def __init__(self,name,r,edge,feather=.62):
  self.name=name;self.rect=r;self.edge=edge;self.feather=feather
 def field(self):
  l,t,r,b=self.rect
  return shape(self.edge,where=(l,t),size=(r-l,b-t),feather=self.feather)
SPARKS=[
 Dot('Sail',(653,514,726,588),'M675 550 L697 534 Q703 527 710 533 L706 542 705 546 Q696 558 681 572 L676 557Z',.94),
 Dot('Heart',(886,407,923,437),'M897 426 Q898 420 904 420 Q906 416 911 418 C915 422 909 429 905 428 L897 428Z',.56),
 Dot('Palm',(914,457,950,490),'M927 475 Q930 469 937 469 L939 473 Q938 480 927 480Z',.87),
 Dot('Belt',(884,542,949,580),'M897 568 Q906 552 920 553 Q926 555 919 560 L905 566Z',1.28),
 Dot('Ember',(1435,212,1476,240),'M1450 227 Q1451 221 1456 222 Q1461 223 1457 229 L1451 230Z',.62)]
TONE=(3549,3587,3618,3635,3642,3647,3650,3653,3656,3658,3660)
def suppress(im):
 for dot in SPARKS:
  mask=dot.field()
  dest=im[box(dot.rect)]
  holes=np.uint8(mask>.13)
  clear=cv.inpaint(dest,holes,3,cv.INPAINT_NS)
  if dot.name=='Sail':
   # The gold patch is on a dark coat whose edge stays stationary.
   h,w=mask.shape
   x,y=rectmap(dot.rect)
   mix=fade(y+.9*x,1185.,1181.)*fade(y+.78*x,1104.,1099.)
   local=U(dest[:,4:9]).mean(axis=1)[:,None]
   coat=U([64,55,49])+U([1.5,1.6,1.4])*np.sin((x-653.)*.1)[:,:,None]
   clear=u8(coat*mix[:,:,None]+U(clear)*(1.-mix)[:,:,None])
  dest[holes>0]=clear[holes>0]
 return im
def pressure(dot):
 a=dot.field()
 if dot.name=='Sail':return a
 tex=atlas()[box(dot.rect)]
 luma=U(gray(tex))
 lo,hi=(53.,154.) if dot.name=='Belt' else (80.,218.)
 return a*fade(luma,lo,hi)
def animation(p,tag,rect,mask,color,z,rate=1.):
 l,t,_,_=rect
 for i,n in enumerate(TONE):
  tex=corrected(color,n);name='Gleam.'+tag+'.'+str(n)
  ref=save(name,paint(tex,mask))
  keys=[]
  for k,a in exposure(n,TONE):
   u=(tick(3618)-tick(k))*rate
   m=chain(camera(k),move(l+.213*u,t-.117*u))
   keys.append(affinekey(k,m,a))
  p.place(name,ref,z+i*.0008,keys,role='glints',element=tag)
def lightspot(p,name,r,paths,width,opacity,rate):
 l,t,x,y=r
 mask=shape(*paths,where=(l,t),size=(x-l,y-t),feather=width)
 color=np.broadcast_to(np.array([201,222,250],np.uint8),(*mask.shape,3))
 animation(p,name,r,mask*opacity,color,13.13,rate)
def build():
 p=Plan()
 for j,dot in enumerate(SPARKS):
  animation(p,dot.name,dot.rect,pressure(dot),atlas()[box(dot.rect)],12.93+.022*j)
 lightspot(p,'Knee',(921,724,984,782),['M935 767 Q950 755 961 754 L963 760Z','M948 754 L965 735 968 742Z'],1.5,.23,1.)
 lightspot(p,'Sidearm',(1065,461,1150,537),['M1081 518 L1132 477 1137 486Z'],2.35,.18,.98)
 lightspot(p,'Blade',(1020,584,1090,683),['M1025 658 L1078 595 1079 605Z'],1.18,.2,1.)
 p.finish('specks')
if __name__=='__main__':build()
