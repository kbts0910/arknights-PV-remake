"""Density, dispersed bokeh and moving windows.
Each luminous shape has a separate trajectory in image coordinates. The
12-pixel meter averages do not include the flying cinders or the ribbon.
"""
from rays import *
BOKEH=D/'orbs'
BOKEH.mkdir(exist_ok=True)
# centre x,y, two radii, clockwise slant, transmission.
PATHS={
 'WestHaze': {5377:(211,498,399,179,-7,1.),5378:(203,503,392,184,-5,.43),5380:(194,495,368,199,-3,0.)},
 'Ember':{5377:(1193,654,157,187,21,1.),5384:(1184,634,162,184,20,1.),5394:(1119,647,185,179,16,1.),5405:(1148,696,180,187,22,1.),5418:(1104,731,184,194,9,1.),5432:(1113,741,173,182,0,.45),5445:(1176,794,185,182,0,0.)},
 'Crown':{5377:(1542,388,172,133,32,1.),5383:(1506,364,185,149,28,1.),5390:(1428,329,169,150,25,1.),5401:(1385,312,172,160,0,.83),5411:(1360,333,215,177,0,.7),5422:(1364,388,247,179,0,.55),5439:(1352,474,261,156,0,0.)},
 'LowerFlame':{5377:(1584,619,183,169,25,1.),5384:(1544,640,185,176,26,1.),5394:(1527,704,199,173,-33,.93),5413:(1544,687,215,191,-38,.91),5427:(1489,760,179,176,-42,.76),5435:(1446,804,132,165,-31,.98),5448:(1407,848,154,172,-17,0.)},
 'GoldRim':{5377:(1866,507,112,141,17,1.),5383:(1907,540,129,150,16,1.),5391:(1899,548,136,148,10,1.),5398:(1963,575,146,169,11,.97),5406:(1952,562,128,164,20,1.),5414:(2018,607,156,179,25,.94),5419:(2058,651,174,178,24,.51),5423:(2096,669,153,179,24,0.)},
 'Band':{5377:(1930,702,148,204,-12,1.),5391:(1946,799,191,218,18,.94),5413:(1902,817,264,219,2,.88),5434:(1830,853,246,209,5,.92),5450:(1745,856,249,202,0,.98),5466:(1677,853,237,212,-13,.97),5484:(1682,875,296,175,-12,.78),5502:(1750,857,332,190,-29,.04),5512:(1800,842,311,169,-37,0.)},
 'SnowFlare':{5437:(1444,903,211,161,0,0.),5448:(1446,911,215,168,0,.48),5456:(1381,843,209,169,0,.85),5467:(1348,903,218,208,-8,.91),5482:(1397,951,243,202,0,.73),5501:(1468,958,258,207,0,.03),5511:(1497,944,265,206,0,0.)},
 'Vapour':{5448:(1491,475,190,316,21,0.),5456:(1473,528,190,305,21,.74),5461:(1421,520,192,304,27,.74),5470:(1374,536,190,274,18,.03),5488:(1332,561,229,265,0,.32),5502:(1437,590,246,246,0,.81),5515:(1475,597,232,247,0,0.)}}
def transmission(n,path,x,y):
 if n<min(path) or n>max(path):return None
 x0,y0,a,b,k,v=tween(path,n)
 if v<.01:return None
 angle=np.deg2rad(k);u=x-x0;q=y-y0
 r=np.hypot((u*np.cos(angle)+q*np.sin(angle))/a,(q*np.cos(angle)-u*np.sin(angle))/b)
 return fade(r,1.43,.61)*v
def lights(n,energy,ambient):
 # We use smooth basis functions for each lobe. Uniform variations in sky
 # colour are carried by the low pass lighting cells, never by an opaque
 # frame. The lens orbs can therefore be suppressed on their own.
 x,y=np.meshgrid(np.arange(160,dtype='float32')*12.+5.5,np.arange(68,dtype='float32')*12.+137.5)
 marks={}
 for name,path in PATHS.items():
  w=transmission(n,path,x,y)
  if w is not None:marks[name]=w
 if not marks:
  yield 'Twilight',energy;return
 # Guard the solar core and avoid imprinting a moving silhouette on an orb.
 exclusion=fade(np.hypot((x-1490.)/74.,(y-position(n)[1])/75.),.31,1.33)
 high=unit(np.maximum(energy[:,:,1],energy[:,:,2])/22.)
 amount=fade(np.maximum(energy[:,:,2],energy[:,:,1]),5.,38.)*(.25+.75*exclusion)
 total=np.sum(list(marks.values()),axis=0)
 share=amount/np.maximum(1.033,total+.033)
 yield 'Twilight',energy*(1.-total*share)[:,:,None]
 for key,field in marks.items():yield key,energy*(field*share)[:,:,None]
def veil(comp,delta):
 # Straight alpha solution that remains stable near black and pure gold.
 c0=np.clip(comp,0.,255.)
 endpoint=np.clip(comp+delta,0.,255.)
 d=endpoint-c0
 reach=np.maximum(d/(255.055-c0),-d/(.055+c0)).max(2)
 alpha=np.clip(1.034*reach+.003,.0,1.)*fade(np.abs(d).max(2),.22,.9)
 pigment=c0+d/np.maximum(.0001,alpha[:,:,None])
 return np.dstack((u8(pigment),u8(alpha*255.)))
def card(before,after):
 e=c.resize(after,(480,204),interpolation=c.INTER_CUBIC)
 z=c.resize(before,(480,204),interpolation=c.INTER_CUBIC)
 mask=veil(z,e)
 return c.copyMakeBorder(mask,1,1,1,1,c.BORDER_REPLICATE)
def panels(n,signals,zero):
 before=zero
 for key,s in lights(n,signals,zero):
  if np.abs(s).max()<.58:continue
  p=card(before,s)
  if p[:,:,3].max()==0:continue
  x,y,r,b=bbox(p[:,:,3],2)
  yield key,p[y:b,x:r],-2.5+4*x,129.5+4*y
  before=before+s
def mount(deltas,zero,dates):
 st=stack(HAZE)
 densities(st)
 st2=stack(BOKEH)
 t=time.monotonic()
 for n,d,b in zip(dates,deltas,zero):
  for key,p,x,y in panels(int(n),d.astype('float32'),b.astype('float32')):
   if key=='Twilight':s=st;z=16.
   else:s=st2;z=17.+.08*list(PATHS).index(key)
   s.still(key+'_'+str(n),p,z,int(n),int(n),x,y,1.,4.)
  if (int(n)-SCENERY)%21==0:print(n,len(st.layers),len(st2.layers),round(time.monotonic()-t,2),flush=True)
 st.dump();st2.dump()
 print('Mounted',len(st.layers),len(st2.layers),flush=True)
def data():
 if (D/'radiance.npz').exists():return np.load(D/'radiance.npz')
 return np.load(R/'cells.tmp.npz')
def check(seq):
 signals=dict(data())
 sc=scenery()
 tiles=[]
 for n in seq:
  i=n-SCENERY
  v=ground(sc,n)
  d=signals['delta'][i].astype('float32')
  b=signals['density'][i].astype('float32')
  count=0
  for key,p,x,y in panels(n,d,b):
   draw(v,p,[x,y-256.,4.,1.,0.],132)
   count+=1
  t,z,a,q=aperture(n)
  v[:t-132]=0;v[z-132:]=0
  v[t-132:t-129]=u8(v[t-132:t-129]*a[:,None,None])
  v[z-135:z-132]=u8(v[z-135:z-132]*q[::-1,None,None])
  ref=shot(n)
  error=c.absdiff(ref,v)
  print(n,count,round(error.mean(),3),np.percentile(error,[95,99,99.9]),round(error[340:621,1130:1786].mean(),3),flush=True)
  tile=fit(np.hstack([ref,v]),.28125)
  c.putText(tile,str(n),(6,20),0,.5,(212,220,245),1,c.LINE_AA)
  tiles.append(tile)
  save(R/f'Lenses_{n}.jpg',np.vstack([ref,v]))
  if len(tiles)==4 or n==seq[-1]:
   save(R/f'Metered_{n}.jpg',np.vstack(tiles));tiles=[]
if __name__=='__main__':
 if 'check' in sys.argv:check(list(map(int,sys.argv[2:])))
 else:
  f=data()
  mount(f['delta'],f['density'],f['dates'])
