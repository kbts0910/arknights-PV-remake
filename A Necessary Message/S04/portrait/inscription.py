"""Animated display inscriptions. Pressed smears, 16 tracked serif letters, and granular lift."""
from vector import *
from scipy.special import ndtr
# Untyped spaces between colours are intentionally kept transparent.
# Each swash retraces a different path, with a separate timing for the first and last character.
LOCK={'One':1346,'Blade':1365,'The':1437,'Earth':1442}
DUST={'One':1385,'Blade':1385,'The':1459,'Earth':1459}
OUT={'One':1405,'Blade':1405,'The':1476,'Earth':1476}
def tick(n):
 return int(n-1 if n in HOLD else n)
@lru_cache(maxsize=16)
def master(word,i):
 return trace(word,i)
@lru_cache(48)
def plate(word,n):
 fn,en,l,r,ad=WORDS[word]
 p=np.zeros((HEIGHT,r-l),U)
 for i,(letter,x) in enumerate(WORDSPECS[word]):
  u,v=master(word,i)
  m=U([[1.,0.,u+shift(word,tick(n),i)-l],[0.,1.,0.]])
  np.maximum(p,warp(v,m,(r-l,HEIGHT)),out=p)
 return p
def press(n):
 x=[1327,1334,1347,1353,1354,1355,1356,1357,1358,1359,1361,1365,1374,1385,1393,1398,1404,1407,1424,1429,1430,1431,1433,1434,1435,1436,1438,1442,1450,1459,1467,1473,1476]
 y=[0.,0.,0.,0.,.48,.81,1.,.79,.57,.43,.31,.20,.17,.17,.17,.17,.05,0.,0.,0.,.28,1.,1.,.78,.54,.42,.34,.29,.29,.29,.29,.24,.16]
 return float(np.interp(tick(n),x,y))
def shade(x,y):
 a=(fade(y,375.,478.)*fade(y,688.,601.)*fade(x,922.,683.)*.3)
 a*=.83+.17*fade(x,0.,151.)
 blue=np.interp(x,[0.,138.,240.,410.,582.,738.,898.],[66.,96.,101.,99.,80.,65.,76.])
 green=np.interp(x,[0.,138.,240.,410.,582.,738.,898.],[61.,75.,81.,84.,62.,55.,72.])
 red=np.interp(x,[0.,138.,240.,410.,582.,738.,898.],[24.,4.,0.,26.,19.,14.,40.])
 return np.stack([blue,green,red],axis=2).astype(U),a
def tintramp(plan):
 # The cool reflected band peaks when the neighbouring inscription fills in.
 x,y=np.meshgrid(np.arange(470,dtype=U)*2,np.arange(176,dtype=U)*2+360.)
 col,alpha=shade(x,y)
 tag='P22_InkBounce'
 ref=save(tag,paint(col,alpha))
 plan.place(tag,ref,14.89,[key(n,0,360.,2.,press(n)) for n in range(1353,1477)])
def palette(word,n,x,y):
 x=np.broadcast_to(x,y.shape) if x.ndim<y.ndim else x
 if word in ('One','The'):
  px=[0,110,210,334,460,627,820]
  g=np.interp(x,px,[62,73,76,73,65,56,49]).astype(U)
  g+=np.interp(tick(n),[1333,1335,1342,1353,1354,1356,1358,1360,1364,1375,1384,1404,1426,1429,1430,1431,1433,1434,1436,1440,1462,1476],
                [5,2,7,10,-6,-22,-10,-4,-1,0,1,-9,5,5,-2,-23,-23,-12,-3,0,0,-6])
  d=fade(y,491,596)*fade(x,458,222)*fade(x,80,166)
  g+=d*1.7
  r=g-10.2+fade(x,462,225)*4.8
  r+=d*(8.1 if n<1354 else 4.9)
  r-=press(n)*5.
  b=g+12.1-2.6*fade(x,356,115)
 else:
  px=[817,980,1100,1230,1410,1550,1773,1920]
  g=np.interp(x,px,[32,35,39,46,53,58,66,58]).astype(U)
  g+=np.interp(tick(n),[1353,1354,1355,1356,1357,1358,1361,1367,1385,1395,1405,1429,1430,1431,1432,1433,1434,1438,1446,1459,1476],
               [5,2,-3,-9,-4,-2,0,0,1,-7,-16,1,-5,-14,-10,-6,-2,0,0,0,-18])
  # The serif R enters with a deeper near-black shadow.
  g+=-4.*fade(x,1320,1050)*fade(n,1435,1431)*(n>=1429)
  r=g-8.4-3.*fade(x,1475,1622)+5.*fade(x,1265,1030)
  b=g+14.5-7.*fade(x,1255,1040)
 return np.stack([b,g,r],axis=2).astype(U)
@lru_cache(1)
def rails():return collect(['captions'])
def cutouts(word,n):
 fn,en,l,r,ad=WORDS[word]
 a=np.zeros((HEIGHT,r-l),U)
 for ly in frames(rails(),n):
  q,k=raster(ly,n,(l,TOP,r,END))
  np.maximum(a,U(q[:,:,3])*U(k/255.),out=a)
 # Thin-out gaps and include the phase of the small type in the inpaint stencil.
 return cv.dilate(np.uint8(a>.135),np.ones((3,3),'uint8'))
def observed(word,n):
 fn,en,l,r,ad=WORDS[word]
 return masks(word)[tick(n)-fn].astype(U)/255.
# Horizontal limits of the moving ink, in absolute screen coordinates.
MAT={
 'One':[(53,403),(57,779),(45,781),(183,748),(198,676),(183,604),(151,601),(125,607),(121,617),(116,638),(115,638),(112,642),(111,646)],
 'Blade':[(1426,1570),(1338,1835),(1339,1892),(1286,1888),(1227,1888),(1202,1888),(1200,1898),(1197,1917),(1195,1919),(1197,1918),(1195,1913),(1195,1913)],
 'The':[(0,562),(0,709),(0,683),(37,697),(72,569),(74,577),(76,580),(76,579),(76,580),(76,582),(76,581)],
 'Earth':[(871,1218),(880,1917),(886,1889),(1011,1875),(1051,1884),(1093,1891),(1118,1900),(1137,1914),(1153,1915),(1161,1917),(1167,1918),(1170,1919),(1176,1919)]}
def swash(word,n):
 first,en,l,r,ad=WORDS[word]
 x,y=np.meshgrid(np.arange(l,r,dtype=U),np.arange(HEIGHT,dtype=U)+TOP)
 lo,hi=MAT[word][tick(n)-first]
 box=fade(x,lo-13,lo)*fade(x,hi+13,hi)*fade(y,420,431)*fade(y,659,649)
 k=observed(word,n)
 gap=cutouts(word,n)
 # The small text passes above the wet mass. Reconnect interrupted serifs underneath.
 k=cv.inpaint(u8(255*k),gap,3.,cv.INPAINT_NS).astype(U)/255.
 level=press(n)
 if word in ('One','The'):
  low=.157+.186*level
  raw=clip((k-low)/(.773-low))
  raw=raw*raw*(3.-2.*raw)
  if word=='The':raw*=fade(k,.155+.151*level,.43+.085*level)
 else:
  raw=clip((k-.088)/.831)
 q=raw*box
 # Remove false ink in the underlying linework while keeping fine dot fields near the sweep.
 count,lab,bounds,_=cv.connectedComponentsWithStats(np.uint8(q>.27))
 good=bounds[:,4]>=57;good[0]=False
 strong=good[lab].astype('uint8')
 nearby=cv.dilate(strong,np.ones((17,33),'uint8'))
 q*=nearby
 if n>=CLEAR[word][0]:
  guide=plate(word,n)
  t=fade(tick(n),CLEAR[word][0]-.3,LOCK[word]+.25)
  q*=1.-t*fade(blur(guide,4.2),.085,.005)
  q+=t*(guide-q)*(.93 if word in ('The','One') else .75)
 return paint(palette(word,n,x,y),blur(q,.36))
# Different patches on the animated letter plane pass through a soft focus.
# Reconstruct the change of focus from the signed error close to the edge, at low frequency.
@lru_cache(24)
def glass(word,n):
 g=plate(word,n)
 target=observed(word,n)
 d=blur(g,5.45)-g
 gap=cutouts(word,n)
 ok=1.-gap.astype(U)
 # Avoid measuring through the physical gap in the lettering or over the small print.
 ok=1.-cv.dilate(1.-ok,None,iterations=3)
 if word in ('The','One'):
  ok*=fade(target,.1,.2)+fade(abs(d),.13,.35)
  ok=clip(ok)
 window=(37,37)
 num=cv.boxFilter((target-g)*d*ok,-1,window)
 den=cv.boxFilter(d*d*ok,-1,window)
 t=clip(num/np.maximum(.006,den))
 # Focus is lens-sized, unlike the hand-made grain.
 p=up(blur(area(t,(32,11)),.48),(t.shape[1],HEIGHT))
 f=fade(p,.303,.94)
 if word in ('One','The'):
  cols=np.arange(p.shape[1],dtype=U)
  f*=.28+.51*fade(cols,290.,481.)
  f*=1.-.71*press(n)
 else:f*=.89
 return f
def blur_local(u,focus):
 return clip(u+(blur(u,5.3)-u)*focus)
# The pressure and speed follow the last few clean exposures; the joined B and L dissolve late.
POROUS={
 'One':[.983,.966,.921,.902,.867,.829,.786,.786,.749,.712,.667,.619,.584,.54,.492,.449,.401,.367,.347,.311,.242,.015],
 'Blade':[.979,.951,.922,.884,.851,.809,.772,.772,.735,.692,.644,.614,.577,.555,.525,.489,.444,.413,.352,.307,.221],
 'The':[.991,.981,.948,.893,.84,.782,.782,.728,.67,.609,.548,.491,.437,.373,.308,.244,.174,.11],
 'Earth':[.99,.963,.916,.874,.819,.77,.77,.698,.636,.579,.507,.442,.376,.302,.255,.194,.137,.084]}
def dry(word,n):
 first,en,l,r,ad=WORDS[word]
 x,y=np.meshgrid(np.arange(l,r,dtype=U),np.arange(HEIGHT,dtype=U)+TOP)
 g=plate(word,n)
 raw=observed(word,n)
 thick=POROUS[word][n-DUST[word]]
 
 # Measure the evolving pressure independently of grain. Keep the fading edge separate.
 ink=cv.boxFilter(g*raw,-1,(39,39))
 support=cv.boxFilter(g,-1,(39,39))
 q=ink/np.maximum(.016,support)
 q[q<.0]=0.
 c=np.sqrt(clip(thick*(1.-thick)))*2.
 density=clip(thick+.37*c*clip(support/.09)*np.clip(q-thick,-.24,.24))
 # The last three frames of the first line have a hard, staggered displacement cut.
 if word=='One':
  if n==1403:density*=fade(x,456.,355.)
  if n==1404:density*=fade(x,350.,299.)
  if n==1405:density*=fade(x,199.,137.)
  if n>1405:density*=0.
 if word=='Blade' and n>=1403:
  ranges={1403:[.395,.371,.334,.343,.325],1404:[.306,.026,.316,.206,.235],1405:[.0,.0,.18,.0,.0]}
  weight=np.interp(x,[1250,1328,1341,1417,1435,1566,1585,1695,1705,1890],np.repeat(ranges[n],2))
  density=weight.astype(U)
 # The paper grain is a superposition of subpixel marks and a coarser print screen.
 seed=2707+list(WORDS).index(word)*57
 fixed=np.random.default_rng(seed)
 rand=np.random.default_rng(seed+tick(n)*41)
 sz=(g.shape[1],g.shape[0])
 texture=.80*rand.standard_normal(g.shape,dtype=U)+.28*fixed.standard_normal(g.shape,dtype=U)
 texture+=.57*dotfield(rand,sz,1.76)+.12*dotfield(fixed,sz,3.5)
 dots=fade(density-ndtr(texture/.99),-.024,.024)*fade(density,0.,.031)
 # The defocused part of the image also disperses, with wider highlights and fewer single pixels.
 optic=glass(word,DUST[word])
 grain=g*dots
 result=.16*grain+.84*blur(grain,.39)
 result=blur_local(result,optic)
 return paint(palette(word,n,x,y),result)
RUNS={'One':[1346,1351,1354,1355,1357,1359,1364,1372,1379,1385],
      'Blade':[1365,1371,1378,1385],
      'The':[1437,1443,1450,1456,1459],
      'Earth':[1442,1448,1454,1459]}
def inscription(plan,word):
 first,end,l,r,mid=WORDS[word]
 z=20.+list(WORDS).index(word)*.51
 tag='P23_'+word+'_'
 for block,a,b,func in [('Sweep',first,LOCK[word],swash),('Dust',DUST[word],OUT[word]+1,dry)]:
  for n in range(a,b):
   if n in HOLD:continue
   tex=func(word,n)
   if tex[:,:,3].max()<3:continue
   name=tag+block+'_%04d'%n
   ref=save(name,tex)
   plan.expose(name,ref,z,n,n+int(n+1 in HOLD),l,TOP)
 # The anchored master is re-exposed for intervals with a different local focus.
 for start,stop in zip(RUNS[word][:-1],RUNS[word][1:]):
  at=(start+stop-1)//2
  focus=glass(word,at)
  for i,(letter,x0) in enumerate(WORDSPECS[word]):
   low,t=master(word,i)
   xbase=low+shift(word,at,i)
   x,y=np.meshgrid(np.arange(t.shape[1],dtype=U)+xbase,np.arange(HEIGHT,dtype=U)+TOP)
   m=U([[1.,0.,xbase-l],[0.,1.,0.]])
   k=warp(focus,m,(t.shape[1],HEIGHT),True)
   opacity=blur_local(t,k)
   if start==1354:at=start
   name=tag+'%d_%s_%04d'%(i,letter,start)
   ref=save(name,paint(palette(word,at,x,y),opacity))
   keys=[key(j,low+shift(word,tick(j),i),TOP) for j in range(start,stop)]
   plan.place(name,ref,z+.01*(i+1),keys)
if __name__=='__main__':
 p=Plan();tintramp(p)
 for k in WORDS:
  inscription(p,k)
  print(k,len(p.layers),flush=True)
 p.finish('type')
