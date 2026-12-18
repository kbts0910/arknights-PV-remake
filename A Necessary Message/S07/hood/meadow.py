"""Near landscape. Independent light wash, snowbank, crosses, weeds and sword."""
from palette import *
from field_fit import PATCHES
A=D/'meadow'
STOPS=[2482,2494,2509,2525,2549,2570,2593,2594,2595,2596,2597,2598]
FLASH={2594:(1.,(1,1,1),.2),2595:(.99,(7,6,5),.6),2596:(.944,(22,20,18),1.1),2597:(.84,(55,51,49),2.1),2598:(.632,(108,105,102),4.6)}

def dome(n,im):
 # Sample the two clean edges of the paper at coarse resolution. Interpolate
 # the invisible centre more brightly above the traveller and colder below.
 sample=c.resize(im[:424],(120,53),interpolation=c.INTER_AREA).astype('float32')
 sample=blur(sample,.72)
 safe=30 if n<2535 else 38
 for y,row in enumerate(sample):
  k=safe if y<31 else min(29,safe)
  right=87 if n>=2577 and y<21 else 83
  x=np.arange(k,right)
  v=x/(right-k)
  t=(x-k)/(right-k)
  centre=np.maximum(0.,1.-np.abs((x-59.)/32.))**1.35
  # A radial wintry glow, keeping left rim values and the distant horizon.
  delta=np.interp(y,[0,25,41,52],[1,2,5,6])+np.interp(n,[2482,2509,2549,2598],[-2,-1,1,0])
  q=row[k-1]+(row[right]-row[k-1])*t[:,None]
  row[k:right]=q+delta*centre[:,None]
  # A few central light readings are unobstructed throughout the walk.
  if y<45 and n<=2593:
   target=np.interp(y,[0,10,18,24,31,37,44],[230,229,228,227,225,222,218])
   fac=1. if y<35 else (45-y)/10.
   row[k:right]+=((target-row[58,1])*fac)*centre[:,None]
 # The close sword and the character's horns must not leak into the sky.
 for y in range(48,53):
  sample[y,93:]=sample[47,93:]+(y-47)*np.float32([-1.20,-1.22,-1.05])
 sample=blur(sample,.49)
 col=c.resize(sample,(1920,424),interpolation=c.INTER_CUBIC)
 return u8(np.concatenate([col,np.repeat(col[-1:],71,axis=0)],0))

def snow(n):
 # Cross-section colours measured from clean, untrampled snow.
 y,x=np.mgrid[398:816,0:1920].astype('float32')
 yy=[398,422,432,439,449,465,490,525,563,595,642,691,733,780,815]
 lum=np.interp(y,yy,[229,232,232,231,224,227,230,233,234,231,227,226,224,223,222])
 # Cyan edge light and slight warmth toward the centre of the exposed paper.
 xx=[0,42,112,205,346,476,582,725,900,1060,1240,1430,1610,1740,1839,1920]
 bright=np.interp(x,xx,[-22,-17,-9,-5,-3,-2,-1,0,0,.5,-1,-3,-6,-9,-17,-26])
 q=unit((y-435)/397.)
 lum+=bright-(4*q)*unit((abs(x-950)-210)/650)
 out=np.dstack([lum-2.5-1.2*unit((-bright-3)/20),lum,lum+5.1+5.2*unit((-bright-3)/17)])
 # Slightly uneven horizon is part of the snowbank. It is painted over the sky.
 ridge=np.interp(x,[0,196,345,474,612,782,976,1190,1420,1580,1790,1920],[429,428,430,430,431,433,434,432,430,426,427,429])
 rng=np.random.default_rng(2482)
 for size,amp in [(43,.6),(180,.45)]:
  ridge+=c.resize(rng.standard_normal((1,size)).astype('float32'),(1920,1),interpolation=c.INTER_CUBIC)*amp
 for size,amp in [((23,128),.59),((83,320),.34),((153,560),.24)]:
  out+=c.resize(rng.standard_normal(size).astype('float32'),(1920,418),interpolation=c.INTER_CUBIC)[:,:,None]*amp
 matte=fade(y-ridge,-8.,10.)
 matte=blur(matte,1.25)
 if n in FLASH:
  gain,lift,s=FLASH[n]
  out=blur(out*gain+np.float32(lift),s)
  matte=blur(matte,s)
 return np.dstack([u8(out),u8(matte*255)])

def movement(n,tag):
 # Translations relative to the physical pivot of each separate plane.
 col={'wood':0,'burial':1,'reed':0,'straw':3,'drift':3,'guard':6,'point':6,'edge':0}[tag]
 b=parallax[:,4*col+3:4*col+5]
 dx=np.interp(hold(n),parallax[:,0],b[:,0])
 q=dx/b[-1,0]
 if tag in ('guard','point'):
  return 218.54*q,12.13*q,1.+.342*q
 p={'wood':(54.18,9.43,.102),'burial':(-35.65,2.60,.065),'reed':(109.93,56.02,.203),
    'straw':(-93.84,48.16,.227),'drift':(-85.,38.,.143),'edge':(-48,18,.10)}[tag]
 return q*p[0],q*p[1],1.+q*p[2]

def pose(n,tag,src,x,y):
 dx,dy,s=movement(n,tag)
 u,v,s0=movement(src,tag)
 px,py,w,h=PATCHES['drift' if tag=='edge' else tag][:4]
 px+=w*.5;py+=h*.5
 t=s/s0
 return [n,px+dx+(x-px-u)*t,132+py+dy+(y-py-v)*t,t,1,0]

def key(st,name,tag,img,src,z,first=NEAR,last=2598):
 l,t,r,b=bbox(img[:,:,3],8)
 if l>=r or t>=b:return
 asset=img[t:b,l:r]
 k=[pose(n,tag,src,l,t) for n in range(first,min(last,2593)+1)]
 if name in ('Windbreak','BentStems','OldTracks','BentCross','FarCross'):
  # The focus travels from the close figure out into the field.
  for p in k:p[4]=np.interp(p[0],[2482,2510,2540,2565],[.54,.65,.86,1.]) if name!='BentCross' else 1.
 if name=='Backfill':
  for p in k:p[4]=np.interp(p[0],[2536,2552,2565],[0,.48,1.])
 if k:st.track(name+'_'+str(src),asset,z,k)
 for n in FLASH:
  if n<first or n>last:continue
  gain,lift,s=FLASH[n]
  drawn=asset.copy()
  if n>2596:drawn[:,:,3]=u8(drawn[:,:,3]*(.93 if n==2597 else .68))
  drawn[:,:,:3]=u8(asset[:,:,:3].astype('float32')*gain+np.float32(lift))
  st.track(name+'_'+str(n),gaussian(drawn,s),z,[pose(n,tag,src,l,t)])

def mark(src,bg,pts,soft,thickness,minimum=2.):
 gate=poly(pts,soft)
 d=bg.astype('float32')-src.astype('float32')
 density=np.maximum(np.abs(d[:,:,1]),np.max(np.abs(d),axis=2)*.65)
 return restore(src,bg,gate,unit((density-minimum)/thickness),.38,pad=1)

def sword(src,bg,n):
 hull={2482:[1556,415,1591,400,1623,429,1700,535,1888,816,1784,823,1710,683,1678,634,1630,667,1592,625,1649,580,1580,477],
       2502:[1603,422,1652,407,1687,426,1760,539,1945,806,1842,852,1744,671,1730,651,1688,700,1634,649,1699,598,1621,481],
       2524:[1669,424,1717,410,1745,439,1840,564,1946,731,1930,850,1876,762,1823,675,1764,731,1700,673,1772,618,1686,476],
       2558:[1746,417,1812,397,1863,467,1950,568,1940,702,1922,685,1882,751,1839,743,1812,704,1873,644,1774,499]}
 return mark(src,bg,hull[n],5,54,2.4)

def paint():
 global parallax
 parallax=np.loadtxt(R/'parallax.csv',delimiter=',')
 parallax[:,0]=[hold(int(n)) for n in parallax[:,0]]
 st=stack(A,NEAR,FAR-1)
 refs={n:b.copy() for n,b in active(sorted(set(STOPS+[2502,2524,2558,2575,2586,2582])))}
 for j,n in enumerate(STOPS):
  prev=STOPS[max(0,j-1)];after=STOPS[min(len(STOPS)-1,j+1)]
  if j==0:k=[[n,0,132,1,1,0],[after-1,0,132,1,1,0]]
  else:
   k=[[hold(t),0,132,1,(hold(t)-prev)/(n-prev) if t<n else 1.,0] for t in range(prev+1,max(n+1,after)) if hold(t)==t]
  st.track('Afterglow_'+str(n),dome(n,refs[n]),1+j*.02,k)
 for n in [NEAR,*FLASH]:
  st.still('Powder_'+str(n),snow(n),2,n,2593 if n==NEAR else n,0,530)
 base=Scene([dict(layers=st.layers)])
 backgrounds={n:base.render(n) for n in [2482,2502,2524,2558,2575,2586,2582]}
 paper=refs[2482]
 bg=backgrounds[2482]
 # Expose each item from a pose where it is visible without crossing the traveller.
 left=mark(paper,bg,[165,434,300,428,315,529,157,533],8,34,1.8)
 key(st,'FarCross','burial',left,2482,5)
 right=mark(refs[2575],backgrounds[2575],[1549,432,1620,434,1664,542,1649,590,1691,620,1609,625,1512,614,1523,557,1512,490],5,53,1.9)
 key(st,'BentCross','wood',right,2575,6)
 spot=mark(paper,bg,[1301,442,1450,450,1456,553,1314,550],8,31,1.9)
 key(st,'HorizonTwig','wood',spot,2482,5)
 # Left channel. The dark stems hidden behind the shoulder only emerge as she turns.
 frost=mark(paper,bg,[6,489,143,513,342,527,398,489,471,502,408,576,303,604,139,597,-5,570],8,22,1.75)
 key(st,'OldTracks','edge',frost,2482,7)
 drift=mark(paper,bg,[-14,747,341,670,414,661,411,711,360,790,293,828,-12,838],9,24,1.8)
 key(st,'Drift','drift',drift,2482,7)
 shoots=mark(refs[2582],backgrounds[2582],[237,783,307,736,386,725,405,648,500,631,574,543,654,530,725,553,766,584,741,673,672,748,615,834,202,836],5,35,2.5)
 # Extrapolate into the invisible foreground with its earlier, unoccluded brush strokes.
 y=np.arange(816,dtype='float32')[:,None]
 low=shoots.copy()
 shoots[:,:,3]=u8(shoots[:,:,3]*fade(y,815.,758.))
 low[:,:,3]=u8(low[:,:,3]*(1.-fade(y,815.,758.)))
 streak=mark(paper,bg,[279,803,426,731,512,721,507,817,275,850],10,24,2.65)
 key(st,'EdgeDrift','straw',streak,2482,8)
 key(st,'BentStems','straw',shoots,2582,9)
 key(st,'Backfill','straw',low,2582,9.02,2536)
 branch=mark(refs[2582],backgrounds[2582],[1450,678,1517,657,1517,591,1552,606,1602,597,1630,710,1683,689,1723,563,1833,596,1793,685,1811,741,1754,830,1460,832],6,38,3.2)
 # Keep the foot of the cross on its own plane.
 root_hole=poly([1498,590,1535,584,1549,593,1578,623,1602,630,1630,637,1641,583,1618,555,1496,563],4)
 branch[:,:,3]=u8(branch[:,:,3]*(1.-root_hole)*fade(y,815.,766.))
 tip=mark(paper,bg,[1606,759,1639,727,1704,676,1713,709,1664,789,1635,811],5,24,2.65)
 key(st,'Burr','reed',tip,2482,10)
 key(st,'Windbreak','reed',branch,2582,9)
 # A soft foreground sword. Change the focus and occlusion drawing twice as
 # it passes in front of the distant marker and exits the right side.
 for src,start,stop in [(2482,2482,2501),(2502,2502,2523),(2524,2524,2557),(2558,2558,2598)]:
  key(st,'Sword','point',sword(refs[src],backgrounds[src],src),src,15,start,stop)
 st.dump()
 return st
if __name__=='__main__':
 paint()
