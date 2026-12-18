"""Paint the five engraved cards under the scroll.
We recover pen density only in world coordinates. All fades, paths, and ordering are animated separately."""
from .silk import *
from Studio.layers import Stack
import functools
@functools.lru_cache(None)
def scan():return footage(740,1125,(0,-124,1920,816))
def textzones(n):
 def up(a,t,s=1.804):return int(a-(step(n)-step(t))*s)
 zones=[(1711,60,1920,110)]
 if n>=973:zones.append((1680,150,1920,198))
 if n>=841 and n<997:
  t=up(258,944)
  zones.extend([(124,t-227,204,t-187),(120,t-14,288,t+31)])
  if n>=864:zones.extend([(111,t+32,723,t+137),(529,t+127,706,t+194)])
  if n>=929:zones.append((119,t+282,494,t+407))
  if n>=946:zones.append((486,t+282,1031,t+406))
 if 997<=n<1048:
  t=up(235,1000,2.50)
  zones.append((121,t-27,545,t+99))
  if n>=1016:zones.extend([(122,t+149,1230,t+266),(663,0,837,437),(701,t+164,1220,t+453)])
 if 1048<=n:
  t=up(474,1083,2.5)
  zones.extend([(962,t-161,1830,t+150),(676,0,1238,133)])
 return zones
def nearest(ink,mask):
 # Fill the unseen parts of a plate for the moving foreground to pass over.
 b=(mask==0).astype(np.uint8)
 if b.sum()==0:return ink
 _,i=c.distanceTransformWithLabels(b,c.DIST_L2,5,labelType=c.DIST_LABEL_PIXEL)
 lut=np.concatenate((np.array([244.],dtype='float32'),ink[mask>0]))
 raw=lut[i]
 deep=c.GaussianBlur(raw,(0,0),9.)
 return np.where(mask>0,ink,.72*raw+.28*deep)
def block(name,bbox,ns,paper=244.):
 x0,y0,x1,y1=bbox
 path=R/(name+'.png')
 if path.exists() and not 'fresh' in sys.argv:return read(path).astype(np.float32)
 shape=(y1-y0,x1-x0)
 accum=np.zeros(shape,np.float32)
 norm=np.zeros(shape,np.float32)
 for p in range(3):
  old=accum/np.maximum(1e-4,norm)
  norm[:]=0;accum[:]=0
  for n in ns:
   top=screen(n)
   if top>=y1 or top+816<=y0:continue
   a=max(top,y0);b=min(top+816,y1)
   sl=np.s_[a-y0:b-y0,:]
   out=scan()[n-740,a-top:b-top,x0:x1]
   grey=c.cvtColor(out,c.COLOR_BGR2GRAY).astype('float32')
   visible=(flags(out)<17).astype(np.uint8)
   visible=c.erode(visible,np.ones((5,5),'uint8'))
   for x,y,r,t in textzones(n):
    i,j=max(0,x-x0),max(0,y+top-a)
    if r-x0<=i or t+top-a<=j:continue
    visible[j:t+top-a,i:r-x0]=0
   if name=='night':
    if n>=1060:visible[max(0,2114-a):,:698]=0
    if n>=1057:visible[max(0,2210-a):,640:841]=0
   if n<847:
    # The title is burning away. Exclude flash, fallen ashes and ash rim.
    visible[:max(0,330-a)]=0
    if n<842:visible[:,:78]=0
   w=visible.astype(np.float32)
   if p:
    err=abs(old[sl]-grey)
    w*=1./(1.+(err/(36. if p==1 else 18.))**2)
   accum[sl]+=grey*w;norm[sl]+=w
 ink=accum/np.maximum(1e-5,norm)
 v=(norm>.16)
 save(R/(name+'_valid.png'),u8(255*v))
 ink=nearest(ink,v)
 # Pull smooth colours into unsupported letter masks with no directional trails.
 q=ink.copy()
 for st in [48,26,13,7,4,3,2]:
  low=c.resize(q,(max(2,int(q.shape[1]/st)),max(2,int(q.shape[0]/st))),interpolation=c.INTER_AREA)
  est=c.resize(c.GaussianBlur(low,(5,5),1.3),q.shape[::-1],interpolation=c.INTER_CUBIC)
  q=np.where(v,ink,est)
 ink=q
 grain=c.GaussianBlur(ink,(0,0),1.18)
 ink=ink+.49*(ink-grain)
 save(path,u8(ink))
 print(name,bbox,v.mean(),flush=True)
 return ink
def ease(x,a,b):
 t=unit((x-a)/(b-a));return t*t*(3-2*t)
def coords(bbox):
 x,y,r,t=bbox
 return np.arange(x,r,dtype=np.float32),np.arange(y,t,dtype=np.float32)[:,None]
def rgba(ink,mask=1.,paper=244.):
 a=unit((paper-ink)/(paper-1.))*mask
 grey=np.full(a.shape,1,np.uint8)
 return np.dstack((grey,grey,grey,u8(a*255)))
def envelope(points,n):
 t,a=zip(*points);return float(np.interp(n,t,a))
def scene():
 s=Stack(D,740,1113)
 # Paper with three sizes of fibres; this is a continuous ground, underneath all five cards.
 rng=np.random.default_rng(346)
 base=np.full((816,1920),243.6,np.float32)
 Y,X=np.indices(base.shape,dtype=np.float32)
 for sz,sigma in [(1,.62),(7,.35),(60,.47),(201,.28)]:
  base+=sigma*c.resize(rng.standard_normal((816//sz,1920//sz),dtype=np.float32),(1920,816),interpolation=c.INTER_CUBIC)
 base-=1.1*((X-900)/972)**2+1.0*((Y-372)/422)**2
 s.still('V01_paper',u8(base),1)
 def card(name,bbox,asset,z,first,last,fade=None,**props):
  x,y,r,t=bbox
  path=[[n,x,y-screen(n),1,envelope(fade,n) if fade else 1,0] for n in range(first,last+1)]
  s.track(name,asset,z,path,**props)
 box=(0,295,935,1000)
 ink=block('scouts',box,range(841,911,2))
 x,y=coords(box)
 taper=ease(y,303,357)*ease(y,978,918)*ease(x,927,854)
 ink[:27]=244
 card('V02_snow_party',box,rgba(ink,taper),2,795,944,[(795,0),(809,.65),(815,1)])
 box=(707,465,1920,1560)
 ink=block('monarch',box,range(865,980,3))
 x,y=coords(box)
 taper=ease(y,480,599)*ease(y,1540,1477)*ease(x,717,816)
 # Fade to paper instead of a rectangle at the lower edge.
 card('V03_throne',box,rgba(ink,taper),3,808,1036,[(808,0),(827,.016),(833,.03),(837,.124),(841,.27),(849,.604),(855,.853),(864,.967),(873,1)])
 box=(0,1210,1085,2075)
 ink=block('duel',box,range(982,1017))
 x,y=coords(box)
 taper=ease(y,1260,1365)*ease(y,1970,1840)*ease(x,1021,810)
 taper*=1-ease(x,630,875)*ease(y,1510,1425)
 card('V04_charge',box,rgba(ink,taper),4,934,1098,[(934,0),(953,.03),(962,.20),(972,.52),(980,.95),(984,1),(1018,1),(1037,.88),(1064,.68)])
 box=(293,1423,1920,2438)
 ink=block('night',box,list(range(1048,1062))+list(range(1034,1048,2))+list(range(1026,1034,3))+list(range(1063,1087,3)))
 x,y=coords(box)
 # The red fork defines the upper rim of a black torn sheet.
 edge=np.interp(x,[295,365,421,510,680,850,978,1071,1160,1424,1920],[2220,2100,2001,1884,1723,1610,1522,1466,1360,1310,1390]).astype(np.float32)
 keep=ease(y,edge-5,edge+5)*ease(x,332,385)*ease(y,2424,2383)
 ink=np.where((x>1590)&(y<1750),np.minimum(ink,25),ink)
 card('V05_arches',box,rgba(ink,keep),5,987,1113,[(987,0),(997,.002),(1001,.013),(1007,.123),(1011,.32),(1016,.596),(1022,.884),(1027,.977),(1036,1)])
 box=(326,2095,1003,2816)
 ink=block('queen',box,range(1073,1102))
 x,y=coords(box)
 fade=ease(y,2100,2186)*ease(x,342,494)*ease(x,1003,946)
 # A white core occludes the tail of the previous card.
 outline=np.zeros(ink.shape,np.uint8)
 c.fillPoly(outline,[np.int32([(427,2807),(877,2811),(901,2733),(855,2707),(847,2554),(764,2455),(850,2392),(884,2321),(866,2251),(968,2182),(834,2216),(804,2190),(750,2158),(705,2161),(653,2202),(611,2243),(619,2325),(568,2333),(577,2373),(532,2389),(568,2467),(510,2577),(527,2678),(557,2705)])-box[:2]],255)
 core=c.GaussianBlur(outline,(0,0),10).astype(np.float32)/255.
 # Upper-left shadow of the dark page is not part of the head drawing.
 taper=ease(y,2186,2254)+core*.94
 taper=unit(taper)*ease(x,1003,969)*ease(x,366,470)
 alpha=unit(taper*fade)
 mono=u8(ink)
 card('V06_witness',box,np.dstack((mono,mono,mono,u8(alpha*255))),6,1043,1113,[(1043,0),(1054,0),(1060,.10),(1065,.36),(1069,.83),(1072,1)])
 box=(0,2413,612,2816)
 ink=block('ruins',box,range(1082,1104))
 x,y=coords(box)
 card('V07_ruins',box,rgba(ink,ease(y,2455,2540)*ease(x,597,437)),6.1,1068,1113,[(1068,0),(1079,.2),(1088,.8),(1093,1)])
 card('V08_scarlet',(0,0,1920,2816),D/'silk_v2.png',7,764,1113,[(764,0),(787,1)],mesh='silk')
 s.dump('scenery.json')
if __name__=='__main__':scene()
