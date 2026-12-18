"""Offset paper scratches and umber wash, independent of the character plane."""
from painting import *
BURN=(3549,3584,3618,3636,3642,3646,3649,3651,3653,3656,3658,3660)
LAND=(3549,3552,3554,3556,3558,3562,3568,3576,3583,3587,3588,3592,3600,3610,3618,3630,3642,3648,3660)
# Offset from the camera's tracked centre, measured on surviving paper flecks.
DUSTX=(-178,-83,-62,-52,-44,-28,-18,-10,-6,-4,-4,-3,-1,0,0,0,-1,-1,-1)
DUSTY=(46,24,17,11,9,5,2,0,0,0,0,0,0,0,0,.8,1.8,2.3,2.5)
SPLASHX=(214,116,81,68,56,45,30,24,17,15,14,12,7,3,0,-4,-7,-9,-12)
SPLASHY=(12,10,4,2,.5,.2,-.8,-1.6,-1.5,-1.6,-1.3,-1.2,-1.,-.6,0,1.3,2.1,3.,4.)
ITEMS=[
 ('Dust',2.,(0,723,116,879),'M0 742 Q45 734 85 749 C114 771 113 816 85 832 Q62 868 0 854 Z'),
 ('Fleck',2.1,(239,712,310,792),'M258 766 Q273 736 290 742 L285 761 276 772Z'),
 ('Ring',2.2,(1842,215,1902,278),'M1851 261 L1863 230 1884 231 1887 244 1867 269Z'),
 ('Slash',2.3,(1598,581,1788,705),'M1610 584 L1668 630 1723 657 1753 660 1765 697 1684 689 1626 644Z'),
 ('Drip',2.4,(1568,646,1631,709),'M1584 678 L1604 666 1621 682 1605 698 1585 697Z'),
 ('Spot',2.5,(1565,358,1615,407),'M1572 389 L1583 365 1596 362 1608 381 1597 394Z')]
def plate(tag,n,rect):
 l,t,r,b=rect
 scale,dx,dy,_=describe(camera(n))
 sx=np.interp(freeze(n),LAND,DUSTX);sy=np.interp(freeze(n),LAND,DUSTY)
 rx=np.interp(freeze(n),LAND,SPLASHX);ry=np.interp(freeze(n),LAND,SPLASHY)
 if tag in ('Dust','Fleck'):
  x=sx+(l-50)*(scale-1.)
  y=sy
 elif tag=='Ring':x=rx*1.13;y=ry-410.*(scale-1.)
 else:x=rx;y=ry+(t-581.)*(scale-1.)
 return sr(scale,l+x,t+dy+y)
def matte(tag,rect,spec,sample):
 l,t,r,b=rect
 m=shape(spec,where=(l,t),size=(r-l,b-t),feather=2.6)
 x,y=rectmap(rect)
 base=background(3618,x,y)
 delta=base-U(sample)
 strength=fade(np.mean(delta,axis=2),1.,7.)*m
 if tag in ('Slash','Spot'):
  # Reconstruct tiny gaps from nearby pigment, suppressing the white pen line.
  strength=cv.morphologyEx(strength,cv.MORPH_CLOSE,np.ones((6,6),np.uint8))
  holes=np.uint8((np.mean(delta,axis=2)<4.)&(strength>.12))
  if holes.any():sample=cv.inpaint(sample,holes,4,cv.INPAINT_NS)
 return sample,blur(strength,.46)
def build():
 p=Plan();ref=frame(N0)
 for tag,z,r,path0 in ITEMS:
  tex,opacity=matte(tag,r,path0,ref[box(r)].copy())
  for n in BURN:
   name='Paper.'+tag+'.'+str(n)
   rgb=corrected(tex,n)
   keys=[affinekey(k,plate(tag,k,r),a) for k,a in exposure(n,BURN)]
   p.place(name,save(name,paint(rgb,opacity)),z+BURN.index(n)*.002,keys,role='stains',element=tag)
 p.finish('stains')
if __name__=='__main__':build()
