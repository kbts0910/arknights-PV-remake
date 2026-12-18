"""Transmitted paper streaks and dark flying ink on the far stone.
F349's existing full figure flurry has its own track. No path below enters it.
"""
from sweep import *
def paired(sheet,n,base,src,rect,mask,name,black=(20.,15.,13.),light=(228.,226.,223.),weights=(.99,.93),fine=1.,shade=1.,shine=1.):
 tile=src[slice0(rect)]
 z=intensity(tile)
 low=blur(z,3.3)
 # Positive and negative impressions on stone have separate pressures.
 # Do not infer new broad swaths of stone from moving the artwork.
 lift=fade(z-low,.6,21.);press=fade(low-z,1.,20.)
 white=(1.-fine*.65)+fine*.65*lift
 dark=(1.-fine*.65)+fine*.65*press
 low0=intensity(base[slice0(rect)])
 f=fade(abs(z-low0),47.,141.)
 white=np.maximum(white,f);dark=np.maximum(dark,f)
 if weights[0]:
  z0=brush(base,src,rect,mask*dark*shade,tint=black,rich=weights[0],tender=True,seed=n)
  sheet.stamp(name+'Ink',rect,z0,n)
 if weights[1]:
  z1=brush(base,src,rect,mask*white*shine,tint=light,chalk=True,rich=weights[1],tender=True,seed=n+1)
  sheet.stamp(name+'Chalk',rect,z1,n)
def fan(sheet,n,v,base):
 # A translucent horizontal spray crosses the stone and the guard.
 r=(1540,100,1860,364)
 x,y=field(r)
 m=stroke(r,'M1553 163 C1635 190 1704 201 1796 119 Q1838 149 1841 294 Q1813 321 1740 340 C1711 266 1627 268 1553 248Z',soft=3.1)
 fore=stroke(r,'M1738 197 L1776 175 1776 327 1731 326Z',soft=4.)
 # Leave the figure of the hilt intact. Concentrate the white scratches
 # on the left stone, and the broken dark fan to the blade's right.
 shine=np.maximum(fade(x,1680.,1644.),fade(x,1691.,1745.)*.84)
 shine=np.maximum(shine,.52*fore)
 shade=fade(x,1637.,1674.)
 shade*=1.-.38*fore
 paired(sheet,n,base,v,r,m,'Across',black=(34.,29.,26.),weights=(1.,1.),fine=.47,shade=shade,shine=shine)
def hawk(sheet,n,v,base):
 # Crossing diagonals in the right margin of the next exposure.
 r=(1610,42,1912,391)
 x,y=field(r)
 top=stroke(r,'M1751 56 L1818 74 1822 128 1747 85Z','M1833 77 L1890 114 1905 192 1845 215 1838 192Z',soft=2.1)
 core=stroke(r,
  'M1630 254 L1689 183 1716 189 1702 215 1646 246Z',
  'M1651 266 L1715 216 1775 219 1790 259 Q1841 240 1889 172 L1898 241 Q1815 294 1778 378 L1749 366 1700 342Z',soft=3.25)
 # The upper and lower strokes are printed separately. The curved lower
 # sheet is only active along the pointed rising clump of strands.
 z=brush(base,v,r,top,tint=(26.,17.,14.),tender=True,rich=1.,seed=343)
 sheet.stamp('Spall',r,z,n)
 soft=1.-.51*fade(abs(x-1724.),24.,9.)
 paired(sheet,n,base,v,r,core,'Rise',fine=.4,shade=soft,shine=.56)
def fall(sheet,n,v,base):
 # The same exposure carries a short pale flick over the upper edge of
 # the black stone, and a long dark sweep descending to the snow.
 r=(1434,0,1654,157)
 m=stroke(r,'M1468 96 L1518 35 1510 -8 1621 -6 Q1551 123 1500 110Z',soft=5.)
 paired(sheet,n,base,v,r,m,'North',black=(32.,23.,21.),weights=(.61,.96),fine=.63)
 r=(1295,222,1559,560)
 x,y=field(r)
 m=stroke(r,'M1360 235 L1488 259 C1569 414 1468 474 1483 540 L1360 562 C1314 471 1439 385 1360 235Z',soft=4.6)
 # The open upper half has just a few detached strands. Avoid taking
 # contrast from the snow ridge behind the dry brush.
 lower=fade(y,334.,402.)
 island=stroke(r,'M1370 240 Q1471 223 1493 299 L1491 327 1419 359Z',soft=2.55)
 h=np.maximum(lower,island)
 ink=1.-.65*fade(x,1480.,1523.)*fade(y,402.,349.)
 paired(sheet,n,base,v,r,m*h,'South',fine=.44,weights=(.98,.94),shade=ink,shine=lower)
def rim(sheet,n,v,base):
 # Entirely outside x=958..1509 covered by the original flurry.
 r=(1559,81,1803,472)
 x,y=field(r)
 upper=stroke(r,'M1636 108 L1711 122 1701 184 1681 222Z',soft=3.4)
 low=stroke(r,
  'M1571 395 L1642 306 C1689 294 1722 247 1742 237 L1766 265 1724 399 1632 439Z',soft=4.35)
 m=np.maximum(upper,low)
 avoid=fade(abs(x-1716.),1.,25.)
 paired(sheet,n,base,v,r,m,'Margin',fine=.59,weights=(.95,.76),shade=.72+.28*avoid,shine=low)
def east(sheet,n,v):
 if n not in (321,343,346,349):return
 base=sheet.render(n,render(n))
 {321:fan,343:hawk,346:fall,349:rim}[n](sheet,n,v,base)
def inspect():
 sheet=Sheet('probe')
 for n,v in grab((321,343,346,349)):
  east(sheet,n,v)
  a=render(n);q=sheet.render(n,a)
  regions={321:[(1495,106,1877,358)],343:[(1612,41,1912,391)],346:[(1450,0,1640,148),(1300,230,1557,560)],349:[(1550,88,1784,449)]}
  for j,r in enumerate(regions[n]):
   tiles=[x[slice0(r)] for x in (v,a,q)]
   print(n,j,*[round(cv.absdiff(tiles[0],p).mean(),3) for p in tiles[1:]],flush=True)
   jpeg('stone'+str(n)+'_'+str(j),np.hstack(tiles))
if __name__=='__main__':inspect()
