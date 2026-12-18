"""Repaint the high vellum leaf, drifting facets and glints on the lower fold.

The sky and robe highlights are drawn in the moving snow coordinate system.
The original weathered finish on the right skirt is sampled only through
small stationary contour masks; the travelling bright dot moves above it.
"""
from snow import *
from fold import snap,RECTS
def shape0(rect,*paths,f=1.,w=0):
 return shape(*paths,where=rect[:2],size=wh(rect),feather=f,stroke=w)
def clipart(p,tag,z,rgba,rect,wind=None,weight=None,first=4417,last=4520):
 for q,start,stop,sigma in RANGE[1:]:
  start=max(start,first);stop=min(stop,last)
  if stop<start:continue
  name='C.Facets.'+tag+'.'+str(start)
  if sigma>.6:rgba0=soften(rgba,sigma,1)
  else:rgba0=rgba
  keys=[]
  for n in range(start,stop+1):
   a=weight(freeze(n)) if weight else 1.
   u,v=wind(freeze(n)) if wind else (0.,0.)
   keys.append(affinekey(n,chain(local('C',n),move(rect[0]+u,rect[1]+v)),float(a)))
  p.place(name,save(name,rgba0),z,keys,role='weather' if wind else 'underpaint',piece=tag,shot=q)
def schedule(keys):
 n,a=np.asarray(keys).T
 return lambda t:np.interp(t,n,a)
def faded(n):return np.interp(n,[4417,4418,4420,4422,4498,4506,4513,4517,4520],[.11,.37,.83,1.,1.,.96,.90,.73,.31])
def remove(p):
 # Small clean pieces of blue fabric are registered in material coordinates.
 # The darkest samples reject snow crossing the cloth before interpolation.
 r=RECTS[1]
 ids=[4424,4431,4438,4447,4456,4468]
 cloth=np.stack([snap(n,v,r) for n,v in grab(ids)])
 texture=np.sort(cloth,0)[1]
 x,y=rectmap(r)
 # Reject a few shared pixels on the tips of the departing flakes.
 z=(x-2257.)**2/25.**2+(y-1298.)**2/24.**2
 mask=np.uint8((gray(texture)>222.)&(z<1.))
 texture=cv.inpaint(texture,cv.dilate(mask,None,iterations=1),3.,cv.INPAINT_NS)
 texture=cv.addWeighted(texture,1.26,blur(texture,1.19),-.26,2.0)
 blue=shape0(r,'M2200 1340 L2214 1304 2266 1262 2313 1248 2314 1272 2281 1310 2249 1347 2215 1355Z',f=3.7)
 chalk=shape0(r,'M2170 1544 L2230 1483 2256 1455 2270 1473 2234 1510 2198 1558Z',f=2.2)
 clipart(p,'Blue',11.44,paint(texture,np.maximum(blue,chalk)),r,weight=faded)
 # Remove an earlier reflection from the black cloak. Only the visible
 # edge and the strip of fabric behind it are repaired.
 r=RECTS[2]
 folds=np.stack([snap(n,v,r) for n,v in grab([4489,4492,4496])])
 texture=np.sort(folds,0)[1]
 flash=shape0(r,'M1364 1380 L1454 1317 1489 1307 1511 1338 1495 1366 1441 1392 1387 1404 1368 1399Z',f=3.25)
 clipart(p,'BlackFold',11.48,paint(texture,flash),r,weight=schedule([(4417,0.),(4430,.0),(4446,.74),(4461,.89),(4477,.99),(4505,1.),(4513,.82),(4520,.17)]))
def flakes(p):
 # The small scalloped dot in front of the blue material.
 r=(2235,1215,2343,1327)
 z=shape0(r,'M2278 1271 C2280 1266 2294 1253 2299 1262 Q2305 1264 2302 1271 Q2305 1274 2299 1278 Q2296 1284 2285 1285 Q2274 1285 2278 1271Z',f=1.13)
 clipart(p,'BluePearl',11.74,paint([248.,248.,254.],z),r,gust)
 # Long winding edge of gold in the narrow dark fold.
 r=(1290,1275,1580,1468)
 z=shape0(r,'M1307 1426 Q1349 1401 1414 1362 L1519 1300 Q1558 1293 1558 1336 Q1556 1350 1524 1358 L1397 1392Z',f=4.4)
 glow=schedule([(4417,.0),(4428,.03),(4454,.24),(4475,.32),(4495,.24),(4517,.08),(4520,0.)])
 clipart(p,'Arc',11.67,paint([194.,214.,241.],z),r,gust,glow)
 z=shape0(r,'M1415 1375 Q1431 1366 1443 1359 C1450 1353 1458 1362 1451 1368 Q1432 1372 1415 1375Z',f=.81)
 clipart(p,'ArcTip',11.71,paint([245.,248.,253.],z),r,gust)
 # Fleck near the last petals in the lower-right corner.
 r=(2172,1390,2325,1548)
 z=shape0(r,'M2267 1437 C2271 1430 2284 1426 2283 1432 C2281 1441 2268 1451 2267 1437Z',f=.91)
 clipart(p,'Leaf',11.73,paint([242.,248.,249.],z),r,gust,schedule([(4417,0.),(4470,.28),(4483,1.),(4498,1.),(4511,.09),(4520,0.)]))
def cloud(p):
 # Dark slip of central sky. Hold the warm taper at the right edge, so
 # the bright cloud can slide independently across the dark blue ground.
 r=(1318,86,1858,327)
 x,y=rectmap(r)
 w=shape0(r,'M1390 116 L1542 121 1740 149 1745 203 1624 250 1505 240 1455 210Z',f=14.)
 wash=U([68.,58.,49.])+fade(x,1637.,1768.)[:,:,None]*U([40.,54.,67.])
 clipart(p,'BlueSky',11.41,paint(wash,w*.28),r,weight=faded,first=4424,last=4513)
 # Curves expressed on the zero-wind board.
 shell=shape0(r,'M1516 113 Q1510 97 1533 66 L1817 58 1844 128 Q1814 167 1741 180 C1692 189 1651 188 1594 186 Q1532 183 1516 159 L1504 144Z',f=2.65)
 top=shape0(r,'M1511 75 C1513 111 1532 143 1559 141 Q1587 139 1652 144 L1714 145 Q1777 152 1850 143 1804 54 1513 51Z',f=2.5)
 cream=U([174.,191.,210.])+fade(x,1697.,1812.)[:,:,None]*U([27.,25.,18.])
 tint=U([231.,237.,245.])+fade(x,1550.,1696.)[:,:,None]*U([-14.,-15.,-13.])
 # Fibre direction on this facet is vertical. Fine rubbed edges are
 # attached to the vellum and have no independent screen-space jitter.
 rng=np.random.default_rng(3441)
 fibres=up(rng.normal(0.,1.,(12,95)).astype(U),wh(r))
 grain=rng.normal(0.,1.,x.shape).astype(U)
 col=cream+(tint-cream)*top[:,:,None]+(2.27*fibres+1.22*grain)[:,:,None]
 bevel=shape0(r,'M1665 146 L1714 149 1782 207 1768 227Z',f=1.9)
 col+=U([8.,8.,10.])*bevel[:,:,None]
 a=shell*(.12+.87*band(x,1550,1728,88.))
 a=clip(a+.18*soft(shell,24.))
 def current(n):
  u,v=gust(n)
  return 28.+u*.94,1.075*v+5.9
 clipart(p,'Vellum',11.68,paint(col,a),r,current,first=4424,last=4513)
 # A smaller and brighter streak moves over the fan on the left.
 core=shape0(r,'M1400 192 Q1402 179 1422 166 L1492 140 Q1512 154 1494 182 L1447 180Z',f=7.4)
 haze=soft(core,19.)
 a=clip(core*.93+haze*.65)
 clipart(p,'Quill',11.69,paint([245.,248.,254.],a),r,gust,first=4424,last=4513)
def build():
 p=Plan()
 p.layers.extend(item for item in json.loads((D/'wind.json').read_text(encoding='utf8'))['layers'] if item['name'] not in ('C.Wind.Fan','C.Wind.Sun'))
 remove(p);flakes(p);cloud(p);p.finish('tide')
def check():
 s=scene(['snow','wide','tide','first','sun','chorus_1','chorus_2','chorus_3','chorus_4','chorus_5','spine','disperse'])
 rows=[];series=[]
 for n in [4427,4438,4450,4467,4470,4492,4502,4516]:
  v=load('check'+str(n)+'.png')
  p=load('exposed'+str(n)+'.png')
  q=s.render(n)
  tiles=[];stat=[]
  for j,rect in enumerate(RECTS):
   a,b,c=[snap(n,u,rect) for u in (v,p,q)]
   nz=(a.max(2)>0)&(b.max(2)>0)
   if not nz.any():continue
   stat.extend([float(cv.absdiff(a,t)[nz].mean()) for t in [b,c]])
   tiles.append(np.hstack([a,b,c]))
  x,y,z=tiles
  t=np.zeros_like(x);t[:y.shape[0] if y.shape[0]<t.shape[0] else t.shape[0],:y.shape[1]]=y[:t.shape[0]]
  t[:z.shape[0] if z.shape[0]<t.shape[0] else t.shape[0],y.shape[1]:y.shape[1]+z.shape[1]]=z[:t.shape[0]]
  dump('tide'+str(n),np.vstack([x,t]))
  print(n,np.round(stat,2),np.round([cv.absdiff(v,t).mean() for t in (p,q)],3),flush=True)
  series.append(stat)
 print('mean',np.round(np.mean(series,0),2))
if __name__=='__main__':
 build()
 if 'test' in sys.argv:check()
