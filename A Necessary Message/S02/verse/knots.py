"""Control paths, in the painting plane in pixels. Cubics also supply a spare drawing for retiming."""
from .silk import *
from .paint import scan
import shutil
def curves():
 mask=np.zeros((2816,1920),np.uint8)
 def path(points,value=255):
  a=[np.array(points[0])]
  for p in points[1:]:
   if len(p)==2:a.append(np.array(p));continue
   x0,x1,x2,x3=a[-1],*np.array(p).reshape((3,2))
   for w in np.linspace(.025,1,40):
    a.append((1-w)**3*x0+3*w*(1-w)**2*x1+3*w*w*(1-w)*x2+w**3*x3)
  c.fillPoly(mask,[np.int32(np.array(a)*16)],value,c.LINE_AA,shift=4)
 # Upper ribbon doubles back on its fold.
 path([(1447,94),(1060,341),(992,408),(929,378),(890,390,881,446,863,481),
       (789,617,709,837,675,996),(632,1135,717,1093,711,1301),
       # At the fold the returning edge steps out to the left; it has no notch.
       (707,1310),(684,1314),(674,1386,656,1466,632,1548),
       (629,1568,632,1584,658,1593),(738,1626),(786,1620,819,1638,865,1620),(808,1601),
       (780,1589,763,1609,698,1580),(718,1467,778,1477,825,1366),(838,1333,801,1359,800,1280),
       (788,1171,734,1131,765,1044),(814,891,858,698,975,479),
       (1014,404,1020,491,1096,434),(1520,69)])
 # Triangular folded fabric with a deliberately unpainted centre.
 path([(914,1237),(833,1333),(861,1416,879,1466,889,1560),
       (1001,1524),(960,1376),(1094,1469),(1211,1445),
       (1150,1400,1049,1334,914,1237)])
 path([(937,1431),(926,1481),(1062,1495),(966,1388)],0)
 path([(434,2065),(478,1936,527,1840,751,1685),(855,1614,924,1552,994,1466),
       (1026,1425,1063,1487,1102,1462),(1146,1441,1172,1438,1190,1436),(1195,1484,1164,1579,1135,1587),
       (995,1567),(949,1655,845,1695,710,1806),(625,1879,586,1994,434,2065)])
 path([(1017,1411),(1030,1375),(1154,1430,1208,1486,1324,1489),
       (1494,1505,1538,1484,1704,1601),(1800,1661,1902,1670,1958,1662),
       (1952,1714),(1866,1723,1721,1723,1660,1700),
       (1533,1622,1506,1639,1235,1547),(1155,1522,1117,1554,1017,1411)])
 path([(1639,1693),(1747,1667,1786,1596,1820,1611),(1987,1706),(1868,1722),
       (1793,1726,1769,1760,1750,1772),(1805,1768,1860,1812,1942,1839),
       (1947,1908),(1791,1925,1762,1911,1736,1872),(1669,1749),(1668,1726,1691,1706,1708,1698)])
 # Ribbon behind the second knot.
 path([(834,1681),(883,1731,882,1717,1045,1783),
       (1195,1843,1226,1963,1325,1975),(1420,1988,1440,1904,1510,1932),
       (1556,1962),(1407,2022,1358,2090,1251,1992),(1175,1924,1094,1854,962,1822),
       (878,1797,851,1752,834,1681)])
 path([(1445,1987),(1580,1897),(1608,1905),(1617,1897),(1672,1965),(1622,1994),
       (1637,2063,1627,2119,1531,2072),(1518,2026),(1448,2079),(1476,2004)])
 path([(1547,1933),(1496,2008,1436,1973,1406,2078),
       (1269,2183,1204,2209,1122,2298),(1009,2421,1031,2530,1007,2700),
       (998,2787,1052,2786,1049,2872),(1142,2887),(1113,2795,1127,2727,1061,2555),
       (1116,2440,1136,2403,1168,2317),(1211,2224,1285,2261,1353,2139),(1484,2049),(1577,1998)])
 # The free end whips back over the sleeve.
 path([(436,2063),(409,2078,387,2092,397,2120),(442,2203,546,2325,609,2434),
       (613,2453,562,2502,604,2513),(688,2524,764,2518,788,2552),
       (793,2564),(779,2542,725,2578,681,2582),
       (621,2563,531,2532,534,2482),(535,2429),(487,2429),
       (369,2373,280,2153,436,2063)])
 return mask
def bake():
 outline=curves()
 save(D/'lace_shape_v2.png',outline)
 # Original cloth masks after excluding the word impressions.
 def field(a):
  d=c.distanceTransform(a,c.DIST_L2,5)-c.distanceTransform(1-a,c.DIST_L2,5)
  return d.astype('float32')
 def edge(p):
  return u8(128+np.clip(p*9,-126,126))
 w,h=960,408
 vw,vh=161,69
 ref=field((c.resize(outline,(w,1408),interpolation=c.INTER_AREA)>127).astype('uint8'))
 X=np.arange(w,dtype=np.float32);Y=np.arange(h,dtype=np.float32)[:,None]
 maps=[];samples=[];audit=[]
 dis=c.DISOpticalFlow_create(c.DISOPTICAL_FLOW_PRESET_MEDIUM)
 dis.setFinestScale(0)
 dis.setGradientDescentIterations(26)
 dis.setVariationalRefinementIterations(10)
 for n in range(810,1104):
  if tick[n]==tick[n-1]:continue
  i=screen(n)
  base=c.getRectSubPix(ref,(w,h),((w-1)/2,(h-1+i)/2))
  crop=c.resize(scan()[n-740],(w,h),interpolation=c.INTER_AREA)
  chroma=flags(crop)
  thresh=(chroma>37).astype('uint8')
  if n<845:
   v=np.load(D/'ignition.npy',mmap_mode='r')
   op=c.resize(v,(w,h))<n-2.0
   thresh=np.where(op,thresh,(base>=0).astype(np.uint8))
  if n>1093:thresh[276:,650:]=base[276:,650:]>=0
  # Fill enclosed dots which are only overprint, leaving the triangular gap open.
  thresh=c.morphologyEx(thresh,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(10,10)),anchor=(5,5))
  thresh=c.morphologyEx(thresh,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(3,3)))
  for invert in (0,1):
   _,objects,stats,_=c.connectedComponentsWithStats(thresh^invert)
   small=stats[:,4]<max(160,320-160*invert)
   small[0]=False;thresh[small[objects]]=invert
  target=field(thresh)
  uv=dis.calc(edge(target),edge(base),None)
  # Coarse-to-fine regularised signed-distance fitting. Limit stretch and tangential flicker.
  length=np.linalg.norm(uv,axis=2)
  uv/=np.maximum(1.,length[:,:,None]/24.)
  uv=c.GaussianBlur(uv,(0,0),6.8)
  for sigma,it in [(9.,6),(5.,6),(3.,5)]:
   for k in range(it):
    u,v=c.split(uv)
    src=c.remap(base,X+u,Y+v,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    err=src-target
    mask=np.exp(-np.minimum(12,abs(target)/6.))*np.exp(-np.maximum(0.,np.minimum(12.,(abs(err)-9.)/8.)))
    mask*=unit(np.minimum(abs(src),abs(target))/-21.+1.)
    gx=c.Sobel(src,c.CV_32F,1,0,ksize=3,scale=1/8)
    gy=c.Sobel(src,c.CV_32F,0,1,ksize=3,scale=1/8)
    t=np.clip(err,-5.,5.)*mask/(.28+gx*gx+gy*gy)
    move=c.GaussianBlur(np.dstack((gx*t,gy*t,mask)),(0,0),sigma)
    uv-=move[:,:,:2]/(.084+move[:,:,2:])
    uv=.78*uv+.22*c.GaussianBlur(uv,(0,0),sigma*.51)
  gi=c.resize(2.*uv,(vw,vh),interpolation=c.INTER_AREA)
  if n<826:gi*=np.interp(n,[810,826],[.09,1])
  maps.append(gi);samples.append(n)
  hit=src>0;truth=target>0
  audit.append((n,(hit&truth).sum()/max(1,(hit|truth).sum())))
  if len(maps)%8==0:print('%d %.2f'%audit[-1],flush=True)
 r=np.array(maps)
 med=np.stack([np.median(r[max(0,k-2):k+3],axis=0) for k in range(len(r))])
 g=.55*r+.45*med
 np.savez_compressed(D/'flutter_v2.npz',t=samples,flow=g.astype(np.float16))
 np.savetxt(R/'silkfit.csv',audit,fmt='%d,%.5f')
 print('flow completed',np.mean(np.array(audit)[:,1]))
if __name__=='__main__':bake()
