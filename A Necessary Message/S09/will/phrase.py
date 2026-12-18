"""'FOR THE GOOD OF HER PEOPLE ...' Small type and its two coloured trails."""
from pen import *
LINE=(1215,527,1781,554)
PALETTE={
 3591:((74,67,67),(99,96,105)),3594:((86,77,71),(105,100,114)),3600:((84,75,76),(102,97,110)),
 3628:((84,76,78),(96,95,107)),3634:((84,76,78),(96,95,107)),3640:((74,64,59),(84,76,77)),
 3646:((45,42,39),(55,49,42)),3651:((29,24,15),(37,29,17)),3654:((23,16,10),(28,19,13)),
 3656:((18,12,10),(21,14,11)),3659:((10,8,9),(13,10,11)),3660:((9,7,8),(10,8,9))}
LEFT=(1232,1232,1249,1237,1308,1347,1379,1399,1409,1416,1421,1426,1430,1433,1436,1438,1441,1442,1445,1446,1447,1449,1451,1452,1453,1453,1453,1454,1454,1455)
RIGHT=(1544,1544,1629,1686,1704,1716,1723,1730,1736,1741,1744,1746,1749,1750)
def hue(n):
 z=U(list(PALETTE.values())).reshape(len(PALETTE),6)
 q=np.array([np.interp(n,list(PALETTE.keys()),col) for col in z.T],U).reshape(2,3)
 return q
def limits(n):
 j=n-3588
 x0=LEFT[j] if j<len(LEFT) else 1456
 x1=RIGHT[j] if j<len(RIGHT) else 1772
 if n>=3624:x0=1458
 return x0,x1
def printcard(v,n):
 x,y=rectmap(LINE)
 start,end=limits(n)
 shape0=U((x>=start)&(x<end)&(y>=530)&(y<=549))
 page=U(v[box(LINE)])
 bg=np.maximum(0.,np.median(U(v[522:528,1215:1781]),axis=0)*.45+np.median(U(v[552:557,1215:1781]),axis=0)*.55)
 # Extend the local stock under horizontal type. A single colour ramp
 # drives the dark ink across the short, letterspaced phrase.
 left,right=hue(n)
 mix=clip((x-start)/(end-start))
 black=left+(right-left)*mix[:,:,None]
 amber=U([72.,145.,238.])
 pad=U(v[520:529,1520:1770])
 level=np.median(pad.reshape(-1,3),axis=0)
 bg=np.minimum(np.maximum(bg,level*.87),level*1.09)
 full=np.broadcast_to(bg,page.shape)
 if n<3591:
  guide=U(load('pen_master.png',0)[395:422,25:591])/255.
  full=full+(amber-full)*guide[:,:,None]
  original,_=project(page,full,amber)
  a=original*fade(U(page[:,:,2])-page[:,:,0],24.,72.)*(1.-guide)
  k=np.zeros_like(a)
 elif n<=3593:
  # Two-colour overprint. Estimate dark density from the red channel,
  # independently recover amber density from cyan extinction, then
  # regularize the sparsest antialias pixels.
  dark=clip((full[:,:,2]-page[:,:,2])/np.maximum(8.,full[:,:,2]-black[:,:,2]))
  w=clip(1.-dark)
  denominator=np.maximum(9.,full[:,:,0]-amber[0])
  c=(full[:,:,0]-page[:,:,0]-dark*(full[:,:,0]-black[:,:,0]))/denominator
  a=clip(c/np.maximum(.09,w))*fade(page[:,:,2]-page[:,:,0],17.,46.)
  under=full+(amber-full)*a[:,:,None]
  k=project(page,under,black)[0]
 else:
  a=np.zeros_like(x)
  k=project(page,full,black)[0]
  if n>3655:
   # Match the fading type's last counters even when quantized to 2 levels.
   k=k*.7+fade(k,.12,.71)*.3
  k*=fade(k,.035,.17)
 a=clip(a*shape0)
 k=clip(k*shape0)
 if n==3588:a[(x>=1270)&(x<1291)]=0.
 return [(amber,a),(black,k)]
def build():
 p=Plan();previews=[]
 for n,v in grab(samples(range(3588,LAST+1))):
  ms=printcard(v,n)
  out=np.full((27,566,3),228,np.uint8)
  for j,(color,water) in enumerate(ms):
   if np.max(water)<.05:continue
   name=('Echo.' if j==0 else 'Message.')+str(n)
   ref=save(name,paint(color,water))
   p.expose(name,ref,17.+j*.2,n,n+int(n+1 in HOLD),*LINE[:2],role='caption')
   out=u8(U(out)+(color-U(out))*water[:,:,None])
  if n in [3588,3590,3591,3592,3593,3595,3599,3606,3615,3626,3638,3646,3651,3656,3659]:
   previews.append(block(np.hstack([v[box(LINE)],out]),n,1132))
 p.finish('phrase')
 dump('cards',np.vstack(previews))
if __name__=='__main__':build()
