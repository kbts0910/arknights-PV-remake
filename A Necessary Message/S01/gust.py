"""Broken arcing bristles at impact exposures. Each event is an editable polycurve and alpha stamp."""
from pigment import *
layers=[]
events=[
# frame, quadratic control polygon on the 1920x560 active strip, bundle width, ink BGR, load
(81,[(1840,39),(1936,78),(1868,162)],39,53,.41),
(96,[(1756,100),(1876,23),(1826,179)],29,44,.7),
(106,[(1660,262),(1815,226),(1858,155)],94,17,.94),
(106,[(1605,238),(1649,175),(1736,153)],66,24,.41),
(106,[(1570,131),(1645,99),(1665,85)],7,21,.72),
(109,[(1546,106),(1521,163),(1544,225)],30,70,.51),
(118,[(89,16),(-25,139),(65,362)],76,247,.59),
(131,[(1790,5),(1758,116),(1908,35)],74,65,.49),
(143,[(-19,77),(61,164),(25,388)],64,240,.69),
(152,[(56,103),(-16,244),(7,285)],76,241,.71),
(172,[(1586,306),(1785,288),(1813,168)],90,22,.87),
(172,[(1621,188),(1707,165),(1745,82)],36,54,.66),
(172,[(1707,218),(1811,151),(1824,246)],54,44,.51),
(177,[(1680,153),(1861,131),(1897,-50)],97,67,.48),
(190,[(1541,84),(1593,125),(1524,195)],45,238,.81),
(206,[(1346,229),(1410,138),(1352,192)],27,61,.5),
(218,[(1506,81),(1549,151),(1504,239)],164,67,.48),
(237,[(1624,24),(1741,91),(1622,279)],58,237,.62),
(252,[(1768,42),(1772,117),(1729,154)],69,242,.41),
(259,[(1713,-10),(1560,19),(1701,148)],62,205,.49),
(271,[(1806,80),(1923,151),(1788,290)],88,59,.67),
(274,[(1553,8),(1601,36),(1631,90)],26,233,.72),
(274,[(3,96),(-2,156),(53,193)],50,65,.24),
(277,[(1575,83),(1680,177),(1610,276)],165,49,.54),
(277,[(1288,452),(1384,385),(1369,276)],107,84,.41),
(277,[(135,115),(183,201),(136,295)],118,(97,88,118),.51),
(281,[(1231,517),(1370,480),(1437,392)],92,64,.54),
(290,[(1499,-42),(1628,12),(1500,190)],116,68,.52),
(294,[(27,282),(-64,350),(92,501)],80,53,.57),
(296,[(1570,144),(1632,299),(1566,459)],103,236,.74),
(299,[(345,117),(377,265),(314,348)],96,59,.51),
(302,[(1048,596),(1170,510),(1071,429)],114,53,.54),
(312,[(1772,414),(1899,372),(1923,265)],78,223,.5),
(315,[(66,111),(151,183),(49,341)],112,83,.58),
(319,[(1311,492),(1392,545),(1427,452)],65,42,.48)]
def bristle(n,points,width,color,load):
 rng=np.random.default_rng(893+n+width)
 pts=np.array(points,float)
 tl=np.maximum(pts.min(0)-width-18,0).astype(int)
 right=np.minimum(pts.max(0)+width+18,[1920,560]).astype(int)
 w,h=right-tl
 canvas=np.zeros((h,w),np.uint8)
 a,b,c1=pts-tl
 t=np.linspace(0,1,196)[:,None]
 spine=(1-t)**2*a+2*t*(1-t)*b+t**2*c1
 tangent=np.gradient(spine,axis=0)
 perp=tangent[:,::-1]*[-1,1]/np.maximum(.1,np.linalg.norm(tangent,axis=1,keepdims=True))
 for j in range(round(width*1.55)):
  spread=rng.uniform(-.58,.58)
  offset=spread*width*(.88+.18*np.sin(3.7*t))+(t-.5)*rng.normal(0,12)
  trace=spine+offset*perp
  pos=rng.integers(1,129);end=rng.integers(max(128,pos+1),196)
  if n in (106,172):
   pos=rng.integers(0,150)
   end=min(196,pos+rng.integers(19,103))
  strength=load*rng.uniform(.28,1.36)*(1-.77*abs(spread))
  while pos<end:
   ln=rng.integers(3,18) if n in (106,172,271) else rng.integers(1,12)
   fil=trace[pos:pos+ln+1]+rng.normal(0,.9,(len(trace[pos:pos+ln+1]),2))
   s=strength*rng.uniform(.35,1.0)
   c.polylines(canvas,[np.round(fil).astype('int32')],False,round(255*s),int(rng.choice([1,1,1,2])),c.LINE_AA)
   pos+=ln+rng.integers(1,14)
 ink=np.full((h,w,3),color,np.uint8)
 ink=to8(ink+rng.normal(0,12,(h,w,1)))
 alpha=to8(canvas.astype('float32')*rng.uniform(.25,1.9,(h,w)))
 file='ink/gust%03d_%02d.png'%(n,len(layers))
 c.imwrite(file,np.dstack((ink,alpha)))
 end=min(t for t in A_TIMES+B_TIMES if t>n)-1
 layers.append(dict(name='Dry_Brush_%03d_%02d'%(n,len(layers)),z=16.8,file=file,keys=[[i,int(tl[0]),int(tl[1]+256),1,1] for i in (n,end)]))
for e in events:bristle(*e)
# Forks and sword edges change dry pigment without shifting their planted bases.
for name in ['A03_Branches','A02_Swords']:
 l=byname(name)
 im=c.imread(l['file'],-1)
 h,w=im.shape[:2]
 Y,X=np.mgrid[:h,:w].astype('float32')
 for i in range(9):
  r=np.random.default_rng(i+49)
  noise=roughnoise(r,16,w,h)
  weight=(1-Y/h)**1.52
  xx=X+(weight*4+.5)*noise
  yy=Y+roughnoise(r,23,w,h)*1.4
  dab=c.remap(im,xx.astype('float32'),yy.astype('float32'),c.INTER_LINEAR)
  dab[:,:,3]=to8(dab[:,:,3]*(1+.39*roughnoise(r,9,w,h)+.25*r.standard_normal((h,w))))
  c.imwrite(f"ink/{name}{i}.png",dab)
 for j,(n,after) in enumerate(zip(A_TIMES,A_TIMES[1:])):
  k=at(l,(n+after-1)//2)
  layers.append(dict(name=name+f'_{n}',z=l['z'],file=f'ink/{name}{(j*7+j//4)%9}.png',keys=[[t]+k for t in [n,after-1]]))
(root/'wind.json').write_text(json.dumps(layers))
