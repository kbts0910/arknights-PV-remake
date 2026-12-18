"""Moveable punches. A single pair of words repeated around an animated baseline."""
from .glyph import *
def period(n):
 return 373 if n<=1588 else 384 if n<=1598 or n>=1641 else 382
def positions():
 scores=np.load(R/'rises.npy')[:,1]
 z=[]
 for n,sc in enumerate(scores,1585):
  y=int(sc.argmax())+132
  if y<181 or n==1642 and y==186 or n==1643 and y==271:y+=period(n)
  if y>659:y-=period(n)
  if n in (1591,1592,1593,1594) and y<300:y+=period(n)
  z.append(y)
 return z
def punch():
 base=[]
 for n in (1616,1617,1618,1619,1620):
  b=positions()[n-1585]
  for j in (0,382):
   box=(992,b+j,694,138)
   bg,ref=field(n,box)
   m=charcoal(bg,ref,18)
   # The dark parts of the blackletter stem disappear against the coat.
   # Use the better-lit impression when the support is dark.
   m[value(bg)<44]=np.nan
   base.append(m)
 import warnings
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',category=RuntimeWarning)
  a=np.nanmedian(base,0)
 a=np.nan_to_num(a,nan=0.)
 a=unit((a-.09)*1.195)
 a[:,:6]=0;a[:,341:546]=0;a[:,-5:]=0
 a[:4]=0;a[-4:]=0
 a=c.morphologyEx(a,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(3,3)))
 # Remove paper marks not connected with any stem or serif.
 mask=(a>.29).astype(np.uint8)
 count,labels,stat,_=c.connectedComponentsWithStats(mask,8)
 keep=(stat[:,4]>36).astype('uint8');keep[0]=0
 a*=c.dilate(keep[labels],np.ones((3,3),np.uint8))
 save(R/'punch.png',u8(255*a))
 return a
# The print head accelerates across the first two scans and slows as it returns.
apertures={
 1585:[11,23,35,49,62,77,94,111,131,155],
 1586:[8,17,25,34,43,52,61,71,80,91],
 1587:[8,17,25,34,43,52,61,71,80,91],
 1588:[6,13,20,27,34,41,49,56,63,71],
 1589:[5,11,17,23,29,35,41,47,53,59],
 1590:[4,9,13,18,23,28,33,38,43,48],
 1643:[-11,-20,-29,-36,-43,-50,-56,-62,-67,-72]}
tails={n:v for n,v in enumerate([34,30,26,23,21,18,18,15,14,13,12,11,10,8,8,7,6,5,4,4,3,3,2,2,1,0,0,0,0,-1,-1,-1,-2,-2,-2,-3,-3,-4,-4,-5,-5,-6,-7,-8,-10,-10,-12,-13,-17,-20,-26,-38],1591)}
def impression(a,n,rng):
 offsets=apertures.get(n)
 if offsets is None:
  last=tails[n]
  offsets=np.rint(np.linspace(0,last,1+min(10,abs(last)))).astype(int).tolist()[1:]
 length=offsets[-1] if offsets else 0
 h,w=a.shape;k=abs(length)
 off=max(0,-length)
 layers=len(offsets)+1
 out=np.zeros((h+k,w),np.float32)
 if k:
  # Dither individual repeat impressions and retain a hard primary edge.
  mote=rng.random((h+k,w),dtype=np.float32)
  for j in range(1,layers):
   f=j/(layers-1)
   y=off+offsets[j-1]
   alpha=a*(1.-f*.72)
   region=out[y:y+h]
   region[:]=np.maximum(region,alpha)
  out=unit((out-mote*1.02)*14)
 peak=out[off:off+h]
 peak[:]=np.maximum(peak,a)
 return out,off
def rise(s):
 a=punch();Y=positions()
 core=c.erode(a,c.getStructuringElement(c.MORPH_ELLIPSE,(3,3)))
 a=unit(a*.835+core*.165)
 rng=np.random.default_rng(456)
 print(Y)
 for n,y in enumerate(Y,1585):
  pitch=period(n)
  mat,off=impression(a,n,rng)
  file=tone(mat,(25,21,19))
  for j in range(-2,3):
   top=y-off+j*pitch
   if top>947 or top+mat.shape[0]<=132:continue
   file=s.still('P_Rise_%04d_%d'%(n,j+2),file,84,n,n,x=992,y=top)
def scratch(s):
 bank=[]
 for n in [1484,1492,1500,1510,1514,1521,1586,1597,1606,1615,1625,1630,1639]:
  p=sample(n)[166:806,:417]
  h=value(p)
  q=c.morphologyEx(h,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(11,11)))
  bank.append(unit((h-q-15.)/np.maximum(227.-q,60.)))
 art=np.median(bank,0)
 art=unit(art*1.095)
 save(R/'chalk.png',u8(art*255))
 # One scratch blooms on three consecutive exposures at the exit.
 for a,b,ink,alpha in [(1478,1640,(241,244,248),1.),(1641,1641,(208,214,239),1.),(1642,1642,(130,161,218),.94),(1643,1643,(61,85,186),.86)]:
  s.still(f'P_Reticle_{a}',tone(art,ink),61,a,b,x=0,y=166,alpha=alpha)
def build():
 s=Stack(D,1477,1715,0,(1920,1080))
 rise(s)
 scratch(s)
 s.dump('rising.json')
if __name__=='__main__':build()
