"""Wind pays out tiny independent scraps of gold and flakes from the hem."""
from city import *
from press import *
from pigment import scene
GUST_N=[4379,4387,4393,4401,4409,4416,4426,4447,4455,4462,4480,4495,4509,4515,4520]
GUST_X=[1501,1498,1494,1491,1486,1480,1477,1465,1461,1458,1448,1438,1430,1428,1426]
GUST_Y=[781,785,789,793,796,799,804,815,818,822,831,837,844,848,851]
def gust(n):
 t=freeze(n)
 return np.interp(t,GUST_N,GUST_X)-1498.,np.interp(t,GUST_N,GUST_Y)-785.
# x, y, radii of the bright central shape, softness, colour, pressure
FLECKS=[
 ('Gold',(1498,785),(9.,4.8),.97,[195.,217.,234.],.96),
 ('Slash',(1590,810),(16.,2.5),1.15,[184.,206.,225.],.91),
 ('Point',(1621,733),(2.1,2.),.65,[202.,217.,237.],.98),
 ('Dust',(1693,773),(22.,12.),2.7,[221.,234.,250.],.94),
 ('Rim',(1706,767),(19.,10.),1.7,[246.,247.,254.],1.),
 ('Lower',(1749,875),(8.,6.),1.96,[246.,248.,253.],1.),
 ('Tail',(1758,860),(14.,11.),3.4,[246.,248.,253.],1.),
 ('Grain',(1757,904),(7.,4.6),1.23,[246.,248.,253.],.96),
 ('Chip',(1792,1022),(7.,5.),1.1,[247.,249.,254.],.95),
 ('Bleed',(1784,1044),(13.,7.),1.05,[243.,248.,251.],.93),
 ('Pool',(1811,1047),(27.,14.),1.6,[244.,246.,253.],.99),
 ('Last',(1831,1045),(13.,9.),1.35,[248.,248.,252.],.98),
 ('Note',(1758,1074),(9.,7.),.86,[242.,245.,255.],.91),
 ('Pearl',(1742,1014),(3.,2.2),.35,[241.,244.,251.],1.),
 ('Dusk',(665,752),(14.,8.),3.7,[242.,244.,251.],.84),
 ('Tilt',(1401,112),(17.,11.),3.2,[187.,217.,236.],.74)]
def motes(plan):
 # The tray is cut to the next camera, so local depth and focus can be
 # revised independently of the painting and the typography.
 for j,(tag,(px,py),radii,sigma,col,opacity) in enumerate(FLECKS):
  w,h=124,112
  z=np.zeros((h,w),U)
  x,y=rectmap((0,0,w,h));x-=w*.5;y-=h*.5
  a,b=radii
  dx=.844*x-.535*y
  dy=.535*x+.844*y
  if tag in ['Gold','Slash','Dusk']:dy+=.168*x
  localshape=np.sqrt((dx/a)**2+(dy/b)**2)
  z=fade(localshape,1.15,.84)
  if tag=='Chip':z=clip(1.81-abs(x)/6.-abs(y)/12.)
  z=blur(z,sigma)*opacity
  for q,first,last,extra in (('B',4376,4416,0.),('C',4417,4417,9.8),('C',4418,4420,4.),('C',4421,4517,.44),('C',4518,4520,4.1)):
   keys=[]
   for n in range(first,last+1):
    dx0,dy0=gust(n)
    if tag in ('Tilt','Dusk'):dx0*=1.36;dy0*=1.36
    u=px+dx0-w*.5;v=py+dy0-h*.5
    value=phase(q,n)
    if n>4496:value*=1.-.11*fade(float(n),4497.,4520.)
    keys.append(affinekey(n,chain(local(q,n),move(u,v)),value))
   name=q+'.Air.'+tag+'.'+str(first)
   ref=save(name,paint(col,blur(z,extra)))
   plan.place(name,ref,11.53+j*.002,keys,role='ember',piece=tag,shot=q)
def soften_foot(bank):
 # The out-of-focus white flowers should enter the following camera
 # without a permanent black shape from the last few frames.
 fix=bank.copy()
 scope=(1400,1599,3144,2112)
 sub=fix[box(scope)]
 x,y=rectmap(scope)
 mask=((y>1680)&(x>1451)&(x<1740)&(gray(sub)<185))|((y>1944)&(x>1542)&(gray(sub)<167))
 nearby=cv.medianBlur(sub,5)
 sub[mask]=nearby[mask]
 z=fade(y,1588.,1700.)*band(x,1490,1808,27.)*fade(U(gray(sub)),228.,195.)
 # Repaint the light under the thorn with an ivory, semi-transparent
 # glaze. It is visible for just a few frames at the end of the shot.
 colour=U([235.,240.,249.])
 sub[:]=u8(U(sub)+(colour-U(sub))*z[:,:,None])
 x,y=rectmap((0,0,*CITY_SIZE))
 mask=fade(y,1675.,1910.)
 q=area(fix,(786,528))
 q=cv.GaussianBlur(q,(0,0),1.6,sigmaY=4.7)
 low=up(q,CITY_SIZE)
 weight=.69*mask*fade(x,1450.,1290.)+.32*mask*fade(x,1470.,1731.)
 weight*=1.-fade(U(cv.Laplacian(gray(fix),cv.CV_32F)).__abs__(),4.,27.)*.68
 fix=insert(fix,low,weight)
 # Cover registration speckles at the outermost native rows.
 med=fix.copy()
 med[1902:]=cv.medianBlur(fix[1902:],7)
 return insert(fix,med,fade(y,1947.,1997.))
def prepare():
 bank=load('city_work.png')
 bank=soften_foot(bank)
 cover=np.zeros(bank.shape[:2],np.uint8)
 for tag,(x,y),(a,b),radius,*_ in FLECKS:
  pad=max(4.,radius*2.)
  px=x+(3 if tag in ('Dust','Rim','Gold','Slash') else 0)
  cv.ellipse(cover,(px,y),(round(a+pad),round(b+pad)),-36,0,360,1,-1)
 # Preserve the clean edge where the lifted sleeve meets the hand.
 protect=shape('M1590 678 L1854 717 1786 820 1724 787 1700 754 1589 702Z',
  'M1734 800 L1795 815 1774 875Z',
  'M1765 925 L1825 923 1901 1074 1860 1097Z',size=CITY_SIZE)
 cover[protect>.7]=0
 # Spots on the orange book occupied by a sword in the closer negative.
 cv.line(cover,(2171,703),(2224,704),1,8,cv.LINE_AA)
 cv.line(cover,(2168,709),(2185,713),1,10,cv.LINE_AA)
 cv.line(cover,(1991,665),(2043,665),1,7,cv.LINE_AA)
 # Fold under the early white caption at the extreme right.
 bank=cv.inpaint(bank,cover,5.,cv.INPAINT_NS)
 # Normalise the sky just outside the aperture; no dark line may descend
 # from the top at the beginning of the camera move.
 zone=(0,70,835,294);v=bank[box(zone)]
 x,y=rectmap(zone)
 t=clip((y-139.)/96.)
 color=U(v[112:143]).mean(axis=0)[None,:,:]
 roof=fade(y,186.,131.)*fade(x,839.,711.)
 v[:]=u8(U(v)+(color-U(v))*roof[:,:,None])
 # Slight sharpness compensation for the second resampling through the
 # camera plane. Do not sharpen the bloom at the lower edge.
 w,h=CITY_SIZE
 adj=cv.addWeighted(bank,1.24,blur(bank,1.11),-.24,0.)
 put(QA/'court_master.png',adj)
 dump('court',adj)
 grid(adj,'court_grid',(0,0,*CITY_SIZE),100,2216)
 grid(adj[870:,400:2300],'feet_grid',(400,870,2300,h),100,1380)
@lru_cache(1)
def material():return load('court_master.png')
if __name__=='__main__':
 prepare()
 p=Plan();motes(p);p.finish('air')
