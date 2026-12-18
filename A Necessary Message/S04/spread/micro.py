"""Set the moving colophons, with three orange impressions before each handoff."""
from .glyph import *
from Studio.layers import draw
A=(69,92,214);K=(40,29,21);WHITE=(217,221,232);GREY=(115,125,118)
def isol(im,col):
 ref=np.array(col,np.float32)
 d=im.astype('float32')-ref
 diff=np.sqrt((d*d).mean(2))
 if col==GREY:
  # The pale grey ink on the dark blue coat.
  dif=unit((24.-diff)/17.4)
  return dif
 if col==A:
  b,g,r=c.split(im.astype('float32'))
  return unit((r-b-38.)/97.)*unit((r-68)/85.)*unit((186.-g)/47.)
 if col==WHITE:return unit((value(im)-133)/78.)
 return unit((66.-value(im))/32.)
def obtain(n,x,y,w,h,col):
 p=sample(n)[y:y+h,x:x+w];return isol(p,col)
def find(matte,mask):
 score=c.matchTemplate(matte,mask,c.TM_CCORR_NORMED)
 _,sc,_,(x,y)=c.minMaxLoc(score)
 def sub(a,b,d):return .5*(a-d)/(a+d-2*b+1e-5)
 dx=sub(*score[y,x-1:x+2]) if 0<x<score.shape[1]-1 else 0.
 dy=sub(*score[y-1:y+2,x]) if 0<y<score.shape[0]-1 else 0.
 return x+float(dx),y+float(dy),float(sc)
def printing(mat,dist,cross=False):
 if abs(dist)<.65:return mat,0,0
 m=int(round(dist))
 if cross:
  x=0;y=max(-m,0);h,w=mat.shape;size=(w,h+abs(m));ker=np.ones((abs(m)+1,1),'uint8')
 else:
  x=max(-m,0);y=0;h,w=mat.shape;size=(w+abs(m),h);ker=np.ones((1,abs(m)+1),'uint8')
 target=np.zeros(size[::-1],'float32')
 target[y:y+h,x:x+w]=mat
 top=c.dilate(target,ker,anchor=(0,0) if m<0 else (ker.shape[1]-1,ker.shape[0]-1))
 rnd=np.random.default_rng(234+m)
 r=np.linspace(0,1,abs(m)+1,dtype='float32')
 gradient=unit((np.arange(size[int(cross)])-(h if cross else w)*.35)/(abs(m)+1))
 if m<0:gradient=gradient[::-1]
 if cross:gradient=gradient[:,None]
 dot=rnd.random(target.shape,dtype='float32')
 alpha=np.maximum(target,unit((top*.99-dot*(1.18+.19*gradient))*12.))
 return alpha,x,y
def step(s,tag,mask,order,vertical=False,z=100):
 keys=[];primary=K
 # Reuse all settled impressions and expose the moving streaks separately.
 base={}
 for n,x,y,col,span in order:
  k=(col,int(round(span)))
  if k in base:
   path,dx,dy=base[k]
  else:
   m,dx,dy=printing(mask,span,vertical)
   path=save(D/f'P_{tag}_matte_{len(base):02d}.png',tone(m,col))
   base[k]=(path,dx,dy)
  if keys and (path!=prev or n!=keys[-1][0]+1):
   s.track(f'P_{tag}_{keys[0][0]}',prev,z,keys)
   keys=[]
  keys.append([n,x-dx,y-dy,1.,1.,0.])
  prev=path
 if keys:s.track(f'P_{tag}_{keys[0][0]}',prev,z,keys)
def verse(s):
 # Left hand black-letter line. The red slug runs ahead of the entry of HER.
 m=obtain(1494,157,520,207,21,K)
 order=[];measure=[]
 for n in range(1478,1527):
  col=A if n<=1480 else K
  x,y,q=find(obtain(n,79,508,379,44,col),m)
  x+=79;y+=508
  if n<=1480:x=[187,177,171][n-1478]
  if n>=1524:x=[121,111,103][n-1524]
  span={1478:7,1479:5,1480:4,1523:3,1524:8,1525:11}.get(n,0)
  measure.append((n,x,y,q))
  order.append([n,x,520,col,span])
 step(s,'Soon',m,order)
 m=obtain(1516,391,520,34,21,K)
 s.still('P_Her_Advance',tone(printing(m,5)[0],A),101,1505,1505,x=453,y=520)
 s.still('P_Her_After',tone(printing(m,4)[0],A),101,1506,1506,x=444,y=520)
 order=[]
 for n in range(1506,1527):
  x,y,q=find(obtain(n,317,510,155,48,K),m)
  if n==1506:x=415-317
  if n>=1524:x=np.interp(n,[1524,1526],[367,350])-317
  measure.append((n,317+x,y+510,q))
  order.append([n,x+317,520,K,4 if n in (1524,1525) else 0])
 step(s,'Her',m,order)
 m=obtain(1539,172,518,140,23,K)
 k=obtain(1607,151,518,140,23,K)
 m=unit(m*1.55+unit(k-.08)*.23)
 order=[]
 for n in range(1527,1644):
  col=A if n<1531 else (29,26,23) if n<1585 else (33,24,16)
  if n<1534:
   x=[299,220,206,199,193,189,185][n-1527]
  elif n<1584:
   x,y,q=find(obtain(n,122,504,261,54,K),m)
   x+=122
   measure.append((n,x,y+504,q))
   if q<.64 or abs(x-np.interp(n,[1534,1543,1552,1562,1570,1583],[183,170,162,157,154,152]))>4:
    x=np.interp(n,[1534,1543,1552,1562,1570,1583],[183,170,162,157,154,152])
  else:x=151.
  order.append([n,x,518,col,{1528:24,1529:12,1530:8,1531:5,1532:4,1533:4,1534:2}.get(n,0)])
 step(s,'Verse_04',m,order)
 np.savetxt(R/'micro_left.csv',measure,fmt=['%d','%.2f','%.2f','%.2f'],delimiter=',')
def right(s):
 mat=obtain(1551,1283,509,308,25,WHITE)
 # Banded exposure at the end of the white line, including the single zoom.
 order=[];measure=[]
 for n in range(1527,1585):
  col=(74,118,212) if n<1530 else (174,201,227) if n==1530 else WHITE
  x=0;y=509;motion=0;trail=0
  if n<1533:
   x=[1416,1344,1331,1321,1315,1310][n-1527]
   trail=[0,18,9,6,5,4][n-1527]
  else:
   x,y,q=find(obtain(n,1227,465,437,139,WHITE),mat)
   x+=1227;y+=465
   if x<1264 or x>1332:x=np.interp(n,[1533,1545,1561,1584],[1305,1287,1275,1270])
   motion={1560:-8,1561:-5,1562:-4,1563:-3,1564:-2,1579:1,1580:2,1581:3,1582:4,1583:6,1584:15}.get(n,0)
   if n==1584:y=489
   measure.append((n,x,y,q))
  if trail:
   q,dx,dy=printing(mat,trail)
   s.still(f'P_Burden_in_{n}',tone(q,col),100,n,n,x=x-dx,y=y-dy)
  else:order.append([n,x,y,col,motion])
 step(s,'Burden',mat,order,True)
 avg=[]
 for n in [1600,1604,1610,1613,1616,1617,1618,1625,1627,1630]:
  m=obtain(n,1273,490,303,62,GREY)
  avg.append(m)
 m=np.median(avg,0)
 m[:,121:146]=np.maximum(m[:,121:146],np.percentile(avg,63,0)[:,121:146])
 m[22:37]=0;m[:3]=0;m[-3:]=0
 order=[]
 for n in range(1585,1644):
  x,y,q=find(obtain(n,1232,442,411,178,GREY),m)
  x+=1232;y+=442
  base=np.interp(n,[1585,1586,1587,1588,1592,1597,1600,1633,1639,1642,1643],[509,505,505,503,495,491,490,490,496,506,514])
  if q<.5 or abs(y-base)>6:y=base
  if n<1589 or n>1641:y=base
  motion={1585:14,1586:5,1587:5,1588:3,1589:2,1590:2,1591:1,1640:2,1641:3,1642:7,1643:13}.get(n,0)
  measure.append((n,x,y,q))
  order.append([n,1273,y,GREY,motion])
 step(s,'Storm',m,order,True)
 col=read(ROOT/'S05/standard/type/SkyCaption.png')
 m=unit(col[:,:,3].astype('float32')/197.)
 order=[]
 for n in range(1644,1716):
  ink=A if n<=1646 else (30,24,22)
  x,y,q=find(obtain(n,1212,431,419,179,ink),m)
  x+=1212;y+=431
  base=np.interp(n,[1644,1645,1646,1647,1651,1657,1663,1670],[458,474,482,486,496,503,506,507])
  if q<.48 or abs(y-base)>4 or n>=1670:y=base
  measure.append((n,x,y,q))
  order.append([n,1248,y,ink,0])
 step(s,'Sky_couplet',m,order,True,102)
 np.savetxt(R/'micro_right.csv',measure,fmt=['%d','%.2f','%.2f','%.2f'],delimiter=',')
def build():
 s=Stack(D,1477,1715,0,(1920,1080))
 verse(s);right(s);s.dump('print.json')
 print(len(s.layers),'tracks')
if __name__=='__main__':build()
