"""Optical density of the two hidden windings in the frosted cover.
Material coordinates remain attached to the travelling jacket. All radii,
lobe widths, colours and the angle-dependent offset are editable nodes.
"""
def frosted_windows(t,u,h):
 # Convert the sheet coordinates to the unit system of the cover drawing.
 xx=mathnode(t,'MULTIPLY',u,1584,-2130,1508)
 v=mathnode(t,'MULTIPLY',h,1074,-2130,1257)
 yy=mathnode(t,'SUBTRACT',1062,v,-1930,1257)
 def light(x,y,a,l):
  v=node(t,'RGB',x,y);v.label=l
  for f,c in a:key(v.outputs[0],'default_value',f,col(c))
  return v.outputs[0]
 paste=light(-1481,1240,[(756,'f3e4d9'),(771,'f2e6de'),(785,'f2eae4'),(812,'f3ebe5'),(833,'eee8e3'),(846,'ece9e5'),
   (855,'eeebe6'),(948,'eeebe6'),(956,'f0ece8'),(969,'ede9e4'),(980,'ece7e2')],'Opal plastic')
 density=animate(t,'Density',[(771,.641),(798,.782),(817,.871),(835,1.27),(846,1.112),(862,1.08),
  (943,1.067),(963,1.017),(968,.854),(972,.665),(976,.318),(980,.063),(983,0)],-1675,1651)
 def radius(xc,yc,aspect,x,y):
  x0=mathnode(t,'SUBTRACT',xx,xc,x,y)
  y0=mathnode(t,'SUBTRACT',yy,yc,x,y-196)
  d=mathnode(t,'MULTIPLY',y0,aspect,x+203,y-196)
  a=mathnode(t,'MULTIPLY',x0,x0,x+410,y)
  b=mathnode(t,'MULTIPLY',d,d,x+410,y-196)
  return mathnode(t,'SQRT',mathnode(t,'ADD',a,b,x+595,y),0,x+783,y)
 def bell(r,rad,width,x,y):
  a=mathnode(t,'SUBTRACT',r,rad,x,y)
  d=mathnode(t,'MULTIPLY',a,a,x+205,y)
  z=mathnode(t,'MULTIPLY',d,-.5/(width*width),x+402,y)
  return mathnode(t,'POWER',2.71828183,z,x+616,y)
 def band(c,lobe,shade,level,x,y):
  mass=mathnode(t,'MULTIPLY',lobe,density,x,y-179)
  a=mathnode(t,'MULTIPLY',mass,level,x+202,y-179)
  return mix(t,a,c,col(shade),x+394,y)
 # As the lens moves the image of each recessed rim slides under the face.
 ox=animate(t,'Drive • X',[(771,619),(836,622),(944,623.4),(961,637.5),(970,647),(980,652)],-2042,3220)
 oy=animate(t,'Drive • Y',[(771,518),(942,518),(961,526),(972,530)],-2042,3000)
 fx=animate(t,'Follower • X',[(771,1104),(942,1106),(961,1122),(971,1133)],-2042,2472)
 fy=animate(t,'Follower • Y',[(771,330),(942,331),(961,338),(972,348)],-2042,2243)
 drive=radius(ox,oy,1.044,-1772,3257)
 follower=radius(fx,fy,1.045,-1772,2471)
 inner=bell(drive,184.6,33.38,-791,3511)
 outer=bell(drive,267.3,33.41,-791,3241)
 light1=bell(follower,89.2,30.89,-791,2560)
 light2=bell(follower,133.5,30.91,-791,2292)
 c=band(paste,inner,'b6a49b',.238,33,3435)
 c=band(c,outer,'b4a9a6',.236,609,3049)
 c=band(c,light1,'b78666',.253,1199,2672)
 c=band(c,light2,'987c72',.199,1811,2264)
 # Three small pressure marks are too far behind the matte to resolve
 # sharply. Their silhouettes become visible through the wipe later.
 for i,(a,b,w) in enumerate([(234,376,30),(192,590,30),(292,616,33)]):
  y=4230+i*460
  r=radius(a,b,1.125,-1680,y)
  c=band(c,bell(r,0,w,-633,y),'735f4c',.069,2492+592*i,1919-341*i)
 # The side bar of the open lamp is seen through the unprinted
 # section of the folded film while the carrier is still half seated.
 field=animate(t,'Amber edge',[(756,.219),(771,.553),(785,.772),(818,.795),(825,.721),(832,.226),(839,0)],1221,-1165)
 hband=bell(xx,92,63,563,-1417)
 vband=bell(yy,515,169,563,-1695)
 kick=mathnode(t,'MULTIPLY',field,mathnode(t,'MULTIPLY',hband,vband,1511,-1461),1724,-1291)
 c=mix(t,kick,c,col('f6c686'),1948,-1155)
 return c
