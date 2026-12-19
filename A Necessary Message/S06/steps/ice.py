"""Cold diffuse sky, reflected in a perspective sheet of textured ice."""
from .ground import *
DICE=D/'ice'
DICE.mkdir(parents=True,exist_ok=True)
def rollup(im,wh=(38,18)):
 return c.resize(im,wh,interpolation=c.INTER_AREA)
def diffused(im,r):
 return c.GaussianBlur(im,(0,0),r)
def fog(n):
 # Sample temperature and brightness at coarse points in the clear snow.
 # Shadows, legs, stems and passing particles are excluded.
 buf=[]
 for t in range(n-3,n+4):
  im=sample(min(2481,max(2419,t)))
  b,g,r=c.split(im.astype('float32'))
  y,x=np.ogrid[:816,:1920]
  low=123.-.061*y
  ok=(g>low)&(np.abs(r-g)<56)&(np.abs(r-b)<75)
  ok[(x>=572)&(x<1316)&(y>=0)]=False
  a=c.erode(ok.astype('uint8'),np.ones((7,7),'uint8'))
  q=c.morphologyEx(im,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(11,9)))
  buf.append(rollup(np.dstack((q*a[:,:,None],a*255)).astype(np.float32)))
 z=diffused(np.mean(buf,0),.73)
 v=z[:,:,3:4]/255.
 bg=z[:,:,:3]/np.maximum(.1,v)
 for y in range(bg.shape[0]):
  js=np.flatnonzero(v[y,:,0]>.42)
  for ch in range(3):bg[y,:,ch]=np.interp(np.arange(bg.shape[1]),js,bg[y,js,ch])
 # A soft pool of sky is visible in the centre. Keep the vignetting at the corners.
 a,b=np.mgrid[0:1:18j,-1:1:38j].astype('float32')
 centre=unit(1.-(b/.42)**2)**2
 light=(11.+7.*(1.-a)-np.maximum(.0,.65-a)*8.)*centre
 bg+=light[:,:,None]*np.array([.68,.76,1.])
 return u8(diffused(bg,.61))
def timing():
 return [2419,2428,2437,2447,2459,2470,2481]
def base(n,refs):
 t=timing()
 i=max(0,min(len(t)-2,int(np.searchsorted(t,n))-1))
 weight=float(unit((n-t[i])/(t[i+1]-t[i])))
 return c.addWeighted(refs[i],1.-weight,refs[i+1],weight,0)
def noise():
 rng=np.random.default_rng(415)
 # World map spans z on the snow from -980 to 5800 mm. All octaves are stationary in this space.
 def octave(w,h):
  q=rng.normal(0.,1.,size=(h,w)).astype(np.float32)
  return c.resize(q,(1680,3480),interpolation=c.INTER_CUBIC)
 a=1.02*octave(43,59)+.79*octave(78,135)+.42*octave(162,336)+.27*octave(332,493)
 a+=.31*c.resize(rng.normal(size=(177,90)).astype('float32'),(1680,3480),interpolation=c.INTER_NEAREST)
 a+=.16*octave(865,1393)
 return u8(128.+36.*a)
def xz(rows,cols=640):
 v,u=np.mgrid[0:816:complex(rows),0:1920:complex(cols)].astype('float32')
 mag=(F*np.sin(level)+(v-CY)*C)/PLANE
 return (u-CX)/mag,(F*C-(v-CY)*np.sin(level))/mag
@functools.lru_cache(1)
def steady_track():
 # Smooth the lateral sway in exposure time, not across duplicate frames.
 ids=[i for i in range(2394,2482) if step(i)!=step(i-1)]
 xs=np.array([camera(i)[0] for i in ids])
 track=gaussian_filter1d(xs,5.,mode='nearest')
 return dict(zip(map(step,ids),track))
def relief(n,grain,maps):
 x,y=maps;cx,cy,cz=camera(n)
 # Retain the foot contact near the soles and damp the wide field of snow.
 contact=np.exp(-(x/295.)**4)
 drift=steady_track()[step(n)]
 cx=drift*.38+(cx-drift*.38)*(.11+.89*contact)
 uvx=x*.5+(840+cx*.5)
 uvy=y*.5+(490+cy*.5)
 r=c.remap(grain,uvx.astype('float32'),uvy.astype('float32'),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 a=np.linspace(0.,1.,r.shape[0],dtype='float32')[:,None]
 d=(r.astype('float32')-128.)/48.*(1.7+5.8*a*a)
 # Coloured scumbling grows sharper and colder towards the near ice.
 u=np.linspace(-1.,1.,r.shape[1],dtype='float32')[None]
 d*=1.+.31*unit(1.-(u/.49)**2)*unit((a-.41)/.58)
 d-=.54*a
 # Tinted cold and warm contours in the reflection of the cloudy sky.
 tone=np.empty((*r.shape,4),'uint8')
 tone[:,:,:3]=np.where((d<0)[:,:,None],[105,74,39],[199,218,225])
 tone[:,:,3]=u8(abs(d)*2.32*(.76+.24*contact))
 return tone
@functools.lru_cache(1)
def ice_map():
 return read(DICE/'Grain.png'),xz(204,480)
def surface(n):
 tile=relief(n,*ice_map())
 return c.copyMakeBorder(tile,1,1,1,1,c.BORDER_REPLICATE)
def settle():
 refs=[fog(n) for n in timing()]
 grain=noise();save(DICE/'Grain.png',grain)
 s=Stack(DICE,2405,2481)
 for j,t in enumerate(timing()):
  im=c.resize(refs[j],(480,204),interpolation=c.INTER_CUBIC)
  im=c.copyMakeBorder(im,1,1,1,1,c.BORDER_REPLICATE)
  f=timing()[j-1] if j else 2405
  b=timing()[j+1] if j+1<len(timing()) else 2481
  k=list(range(f,b+1))
  s.track(f'Frost_Sky_{t}',im,31+j*.001,[[n,-4,-4,4.,1. if n>=t or not j else (step(n)-step(f))/(step(t)-step(f)),0.] for n in k])
 maps=xz(204,480)
 last=0
 for n in range(2405,2482):
  if step(n)==step(n-1):continue
  relief_tile=relief(n,grain,maps)
  tile=c.copyMakeBorder(relief_tile,1,1,1,1,c.BORDER_REPLICATE)
  s.still(f'Frost_Air_{n}',tile,32,n,n+int(step(n)==step(n+1)),x=-4,y=-4,s=4.)
  last=n
 s.dump()
def check():
 scene=Scene([DICE/'layers.json'])
 for n in (2419,2437,2452,2474):
  im=scene.render(n)
  save(Q/f'pool_{n}.jpg',fit(np.vstack([sample(n),im]),.42))
  print(n,im[::164,960].tolist(),flush=True)
if __name__=='__main__':settle();check()
