"""Rock, trunk, sword and powder. Seven re-inked planes use the tracked
coordinates of the two original camera moves. The mask for each gust is
independent of both cameras and never includes the walker."""
from .crags import *
from .slope import value
from S01.glaze.pressure import crop
from Studio.layers import draw,textures
X,Y=np.meshgrid(np.arange(1920,dtype='float32'),np.arange(560,dtype='float32'))
TIMES=[224,227,231,234,237,240,243,246,249,252,256,259,262,265,268,271,274,277,281,284,287,290,294,296,299,302,306,309,312,315,319,321,324,327,331,334,337,340,343,346,349]
LIP=[(88,546),(220,529),(332,491),(412,464),(512,452),(553,407),(597,430),(654,352),(699,339),(726,382),(791,286),(870,249),(908,254),(1048,349),(1095,320),(1153,203),(1340,190)]
TRACK=[(714,-45),(955,-45),(921,50),(928,107),(923,228),(915,279),(873,303),(777,346),(728,398),(694,361),(740,292),(718,180),(726,111)]
TRADE=[(29,86),(26,-23),(149,-21),(137,76),(162,140),(159,230),(130,233),(126,342),(100,368),(54,362),(38,187),(4,167),(4,105)]
old=json.loads((D/'breeze/arcs/layers.json').read_text())
cuts=Scene([old],origin=256,h=560)
def mask(pts,s,xx,yy,r=5):
 a=np.zeros_like(X)
 p=np.array(pts,dtype='float32')*s+[xx,yy]
 c.fillPoly(a,[np.int32(np.rint(p))],1.)
 if r<1:return a
 d=c.resize(a,(480,140),interpolation=c.INTER_AREA)
 d=c.GaussianBlur(d,(0,0),r*.25)
 return c.resize(d,(1920,560),interpolation=c.INTER_LINEAR)
def wind_block(n):
 # Exclude any existing independent bristle. This prevents a dark halo
 # where two semitransparent sketches would otherwise lie on each other.
 dst=np.zeros_like(X,dtype='uint8')
 for ob,pose in cuts.byframe.get(n,[]):
  l,t=map(int,pose[:2])
  if l<900:continue
  a=textures.get(ob['file'])[:,:,3]
  roi=dst[t:t+a.shape[0],l:l+a.shape[1]]
  np.maximum(a,roi,roi)
 return 1.-unit(c.dilate(dst,np.ones((5,5),np.uint8)).astype('float32')/63.)
def refill(st,t,end,src):
 rx,ry,rs,_,*_=state(R['keys'],t)
 bx,by,bs,_,*_=state(B['keys'],t)
 ry-=256;by-=256
 xx=(X-rx)/rs;yy=(Y-ry)/rs
 bx0=(X-bx)/bs;by0=(Y-by)/bs
 # Measured paper height at the lower snow shelf. The lip is irregular
 # and has its own bristles, completely separate from the deep upper bole.
 h=np.interp(xx,*np.float32(LIP).T).astype('float32')
 shelf=unit((yy-h+41.)/39.)*unit((xx-65.)/52.)
 trunk=mask(TRACK,rs,rx,ry,9.)
 pole=mask(TRADE,bs,bx,by,7.)
 upper=unit((247.+.1*(xx-740.)-yy)/54.)
 crest=unit((yy-h+29.)/26.)
 upperwood=trunk*unit((h-yy+45.)/53.+upper)
 barrel=unit((by0-100.)/20.)
 shaft=unit((by0-142.)/27.)
 shotedge=unit((bx0+3.)/12.)*unit((168.-bx0)/10.)
 blade=unit(1.32*pole)*shotedge
 # Tone the deposits on the local white and keep the steel cool.
 b,g,r=c.split(src.astype('float32'))
 sparkle=np.random.default_rng(532821+t).standard_normal(g.shape,dtype='float32')
 bound=(.986 if t>230 else .97)
 gain=np.interp(t,[224,227,231,234,237],[.08,.116,.045,.01,0.])
 g=unit((g-255.*gain)/(255.*(1.-gain)))*255.
 g=g*.846+c.GaussianBlur(g,(5,5),.82)*.154+sparkle*.62
 pigment=value(g,.39*sparkle)
 # Bright open paper between the upper branches is reserved for sky.
 allow=wind_block(t)
 fresh=unit((223.-g)/98.)
 sel=unit((unit(shelf+trunk+blade)-.05)/.62)
 base=allow*(.5+.49*unit(sel+fresh))
 base*=unit((X-839.)/106.)*unit(unit((Y-294.)/82.)+unit((xx-600.)/82.))
 # A crossing dry vortex is kept as a separate plane. Even at peak
 # opacity the steel, wood and rock remain accessible.
 streak=np.zeros_like(X)
 if t in (234,237,252,259,271,274,277,287,290,294,296,309):
  x,y,bw,bh={234:(817,100,79,134),237:(899,74,81,99),252:(891,91,83,97),259:(786,51,101,83),271:(943,82,76,83),274:(849,102,87,115),277:(783,164,101,110),287:(777,97,81,134),290:(819,85,117,126),294:(848,249,93,134),296:(810,186,95,121),309:(756,57,97,126)}[t]
  streak=unit((1.12-np.hypot((xx-x)/bw,(yy-y)/bh))/.38)
 # Cross-guard, hilt and blade are separate. Alpha weights are split by
 # projected energy to avoid dark cut lines on the silver guard.
 weight=bound*base*unit(1.32*shelf+1.36*trunk+1.23*blade+.88*streak)
 rem=weight.copy()
 def expose(label,z,m):
  nonlocal rem
  a=unit(rem*m)
  rem=unit((rem-a)/np.maximum(.00001,1.-a))
  if a.max()<.04:return
  im=u8(np.dstack((pigment,a*255.)))
  crop(st,f'B10_{label}_{t}',im,z+.38,t,end)
  row=st.layers[-1]
  if t==349:
   k=row['keys'][-1]
   row['keys'].extend([[352,k[1]-3,k[2],1,.8,0],[356,k[1]-6,k[2],1,.4,0],[359,k[1]-11,k[2],1,.14,0],[362,k[1]-13,k[2],1,0,0]])
 expose('Bristle',16.61,streak)
 expose('Grip',16.60,blade*(1.-barrel))
 expose('Guard',16.56,blade*(1.-shaft))
 expose('Steel',16.53,blade)
 expose('Bark',16.50,upperwood)
 expose('Rubble',16.46,unit((yy-h-36.)/104.)*unit((799.-xx)/162.))
 expose('Snowcap',16.44,1.)
 print(t,len(st.layers),flush=True)
def main():
 st=Stack(E,224,351,256,(1920,560))
 for i,(t,b) in enumerate(grab(TIMES)):
  end=TIMES[i+1] if i+1<len(TIMES) else 352
  refill(st,t,end,b)
 st.dump('stone.json')
if __name__=='__main__':main()
