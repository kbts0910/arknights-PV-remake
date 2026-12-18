"""Motion of the glancing ribbon across the lens.
The two crossings have opposite optical polarity. The second crest is mirrored."""
from .pan import *
from scipy.optimize import least_squares
SWEEP=[2683,2684,2685,2687,2688,2689,2870,2871,2872,2873,2874,2875]
TRACE=[
 (0,310),(100,348),(205,364),(310,360),(411,327),(510,268),(618,208),(656,206),
 (707,235),(782,320),(861,476),(914,539),(1005,600),(1055,567),(1118,488),(1190,386),
 (1283,229),(1354,192),(1440,175),(1522,136),(1660,34),(1766,-65),(1919,-139)]
def previous(n):return n<=2690
def unmirror(n):
 return src(n) if previous(n) else src(n)[:,::-1]
def zero(n):
 return (2687-n-int(n<2686) if previous(n) else 2873-n)*249.
def predicted(n):
 x=np.arange(1920)
 return PchipInterpolator(*np.array(TRACE).T)(x)+zero(n)
def survey(n):
 # Sample the low-frequency streak profile at the extremes and apex.
 print(n,zero(n),flush=True)
 q=c.GaussianBlur(unmirror(n),(0,0),5)
 for x in [40,183,381,600,724,784,842,931,1000,1137,1289,1460,1670,1890]:
  y=round(predicted(n)[x])
  rng=np.array([-155,-108,-68,-33,0,33,68,108,155])+y
  if (rng>=816).all() or (rng<0).all():continue
  v=[(".".join(map(str,q[a,x][::-1])) if 0<=a<=815 else "-") for a in rng]
  print(x,y,' '.join(v),flush=True)
from .knots import compose,BANK,J
from Studio.layers import over,draw,textures
from scipy.special import erf
from scipy.ndimage import median_filter,gaussian_filter1d
# Finger width, stroke softness, pigment wash (BGR), and rise over the paper.
BRUSH=[
(0,37,21,78,125,220,38),(192,41,25,79,134,231,41),(412,56,28,72,105,227,46),
(609,46,27,74,136,236,44),(695,45,23,73,125,226,27),(817,97,45,70,96,231,21),
(937,44,23,68,95,227,46),(1008,42,23,68,107,227,59),
(1114,84,45,66,74,170,42),(1183,111,48,57,60,143,21),
(1280,69,33,74,98,218,25),(1368,58,29,77,103,225,28),
(1476,78,38,80,92,184,31),(1664,72,32,77,104,224,34),
(1800,54,27,82,134,228,51),(1919,36,22,88,151,233,58)]
def under(n,final=False):
 from Studio.edit import project
 # The last opening uses only a small wedge of distant sky.
 if previous(n):
  return project('S07/hood').render(min(n,2688))[132:948]
 if final and (D.parent.parent/'S08/letter/layers.json').exists():
  return project('S08/letter').render(n,lambda base,o,p,k:o.get('front',False))[132:948]
 return src(2876).copy()
def material(n):
 return compose(n)
def mirror(q,n):
 return q if previous(n) else np.ascontiguousarray(q[:,::-1])
def seed(n):
 x=np.arange(1920)
 h=predicted(n)
 a=PchipInterpolator(np.array(BRUSH)[:,0],np.array(BRUSH)[:,1:],axis=0)(x)
 v=1. if previous(n) else -1.
 return np.column_stack([h,a[:,0],a[:,0],a[:,1:]])
def profile(t,wa,wb,r,b,g,h,a):
 # t is positive into the paper. Coverage and visible pigment differ on
 # either side of the optical axis due to the tip of the brush curling over.
 A=.5+.5*erf((t+wa)/(1.4142*r))
 L=.5+.5*erf((t-wb)/(1.36*r))
 u=np.maximum(-1.3,np.minimum(1.38,t/np.maximum(wb,24.)))
 glow=np.maximum(u,0.)**1.5
 c0=b+(a*.19)*glow+2.2*np.maximum(-u,0.)
 c1=g+a*(.25*u+.75*glow)
 c2=h+(252.-h)*(.22*u+.38*glow)
 return A,L,np.stack((c0,c1,c2),axis=-1)
def fit_profile(n):
 v=1. if previous(n) else -1.
 ref=mirror(src(n),n);sky=mirror(under(n),n);pig=mirror(material(n),n)
 guide=seed(n)
 rows=[]
 grid=np.arange(0,1920,21).tolist()+[1919]
 # The stroke is wider at a steep angle and narrows at the two bends.
 scales=np.array([15.,16.,16.,9.,13.,22.,20.,31.])
 low=np.array([-65.,15.,14.,10.,29.,30.,65.,-9.])
 high=np.array([65.,192.,192.,91.,142.,210.,254.,113.])
 for x in grid:
  j=guide[x].copy();h=j[0];j[0]=0
  iy=np.arange(0,816,5)
  iy=iy[abs(iy-h)<j[1]*2.4+89.]
  if len(iy)<8:
   rows.append([x,*guide[x]]);continue
  samples=np.clip(np.arange(x-7,x+8,3),0,1919)
  px,py=np.meshgrid(samples,iy);px=px.ravel();py=py.ravel()
  if not previous(n):
   # A line of type is exposed separately above the lens.
   ok=~((px>1384)&(py>400)&(py<583))
   if ok.sum()>9:px=px[ok];py=py[ok]
  dh=py-guide[px,0]
  base=sky[py,px].astype('float64')
  art=pig[py,px].astype('float64')
  goal=ref[py,px].astype('float64')
  def cost(z):
   upper,film,col=profile((dh-z[0])*v,*z[1:])
   out=base*(1.-upper[:,None])+upper[:,None]*(film[:,None]*art+(1.-film[:,None])*col)
   return np.r_[(out-goal).ravel(),(z-j)/scales*27.]
  solution=least_squares(cost,j,bounds=(low,high),loss='soft_l1',f_scale=16.,max_nfev=19,x_scale=scales)
  p=solution.x;p[0]+=h
  rows.append([x,*p])
 z=np.asarray(rows)
 ch=z[:,1:]-guide[z[:,0].astype(int)]
 # Smooth offsets along the ribbon, preserving local creases of the centre line.
 ch=gaussian_filter1d(.58*ch+.42*median_filter(ch,(3,1),mode='nearest'),.87,axis=0,mode='nearest')
 z[:,1:]=guide[z[:,0].astype(int)]+ch
 return z
def capture(ids):
 result={}
 for n in ids:
  ctrl=fit_profile(n)
  result[n]=inline(ctrl)
  print(n,np.round(np.median(ctrl[:,1:],axis=0),1),flush=True)
 (D/'flare.json').write_text(json.dumps(result,indent=None),encoding='utf8')
@functools.lru_cache(None)
def keys():return json.loads((D/'flare.json').read_text())
# Restrict the rim to one moving brush, even in the frames where only a
# fraction of a wing is visible. Width and translucency are spatial fields.
RIM=[ # x, centre, half to dark, half to white, blur, reverse half to dark, reverse half to white
 (0,317,34,36,18,37,36),(116,354,39,43,16,43,38),(245,366,47,47,16,47,45),
 (383,337,61,53,17,56,54),(505,270,62,57,21,65,57),(613,210,48,51,20,61,49),
 (660,205,44,48,21,48,45),(701,225,48,50,24,53,50),(754,278,59,75,27,73,66),
 (800,355,77,94,37,85,89),(846,443,105,82,39,87,99),
 (904,530,79,66,29,63,82),(960,581,48,48,22,57,49),
 (1003,598,50,42,18,46,49),(1049,576,54,48,22,51,55),
 (1094,532,77,66,27,76,72),(1146,449,124,93,38,93,113),
 (1204,346,110,102,42,104,106),(1268,259,83,98,31,97,90),
 (1330,205,53,70,26,71,56),(1401,179,68,65,24,65,72),
 (1470,151,81,78,24,74,86),(1551,107,85,77,24,75,86),
 (1656,32,84,81,23,77,83),(1766,-54,65,61,19,56,64),
 (1840,-94,36,39,16,43,39),(1919,-118,20,24,17,27,18)]
@functools.lru_cache(1)
def rim():
 a=np.array(RIM)
 return PchipInterpolator(a[:,0],a[:,1:],axis=0)(np.arange(1920)).astype('float32').T
def developed(n):
 f=previous(n)
 target=np.array(keys()[str(n)])
 xx=np.arange(1920)
 h,a,b,r,c,d=rim()
 if not f:a,b=c,d
 guide=seed(n).astype('float32')
 p=PchipInterpolator(target[:,0],target[:,1:],axis=0)(xx).astype('float32')
 h=h+zero(n)
 times=SWEEP[:6] if f else SWEEP[6:]
 # The dye can move through the stroke, but the cross-section cannot fan
 # out suddenly when it crosses a hand, a letter or a part of the banner.
 h=h+np.clip(gaussian_filter1d(p[:,0]-h,24.),-14.,14.)*.6
 a=a+np.clip(gaussian_filter1d(p[:,1]-a,20.),-14.,15.)*.68
 b=b+np.clip(gaussian_filter1d(p[:,2]-b,19.),-14.,15.)*.66
 r=r+np.clip(gaussian_filter1d(p[:,3]-r,26.),-6.,6.)*.51
 # Copper at the bottom of the loop, carmine over the crest and bright
 # orange on the wings. At the exit the wash is lit from the opposite side.
 if f:
  guide[:,5]+=np.interp(xx,[0,300,600,1050,1700,1919],[32,23,7,15,-1,14])
  guide[:,6]+=np.interp(xx,[0,430,1010,1700,1919],[15,11,5,0,12])
 else:
  guide[:,5]-=np.interp(xx,[0,350,738,1100,1540,1870],[4,5,11,22,3,3])
  guide[:,6]-=np.interp(xx,[0,360,842,1117,1180,1260,1680],[3,0,2,45,28,6,0])
 tint=p[:,4:]-guide[:,4:]
 rad=np.array([14.,32.,27.,35.],np.float32)
 b0,g0,r0,bloom=(guide[:,4:]+np.clip(tint,-rad,rad)*.74).T
 if f:
  # The oblique tail trails the central fold by a little over one frame
  # width of the sharp edge, especially as it enters at lower right.
  h=h+np.interp(xx,[0,610,800,1000,1150,1290,1480,1690,1900],[0,4,0,1,11,20,12,7,27]).astype('float32')
  b0-=5.*ease(xx,1100,1670).astype('float32')
  g0-=6.*ease(xx,1060,1350).astype('float32')
 return h,a,b,r,b0,g0,r0,np.maximum(bloom,19.)
def gleam(n):
 y,x=np.indices((816,1920),np.float32)
 floor={2683:1006.,2684:759.,2685:505.,2687:258.,2688:13.}[n]
 peak=.098+.26*np.exp(-((x-269.)/350.)**2)
 return np.exp(-((y-floor)/241.)**2)*peak
def bloom(n,q):
 # A diffuse warm reflection on the snow, left of the crossed standards.
 if n not in (2683,2684,2685,2687):return q
 y,x=np.indices(q.shape[:2],np.float32)
 centre,scale,extent={2683:(872.,.13,197.),2684:(710.,.30,231.),2685:(501.,.29,228.),2687:(189.,.18,274.)}[n]
 alpha=np.exp(-((x-263.)/441.)**2-((y-centre)/extent)**2)*scale
 sky=np.empty_like(q);sky[:]=[149,175,245]
 return c.blendLinear(q,sky,1.-alpha,alpha)

def pass_light(n,painting):
 h,wa,wb,r,b,g,h0,a=developed(n)
 t=(np.arange(816,dtype='float32')[:,None]-h[None])*(1. if previous(n) else -1.)
 A,L,col=profile(t,wa,wb,r,b,g,h0,a)
 # Low-energy coloured haze just inside the wings.
 im=mirror(painting,n)
 alpha=u8(A*255.)
 pigment=c.blendLinear(im,u8(col),L,1.-L)
 q=mirror(np.dstack((pigment,alpha)),n)
 q[q[:,:,3]==0]=0
 return q
def proof(numbers,final=False):
 for n in numbers:
  tile=pass_light(n,material(n))
  q=bloom(n,under(n,final).copy())
  over(q,tile)
  ref=src(n)
  err=c.absdiff(q,ref)
  band=(tile[:,:,3]>9)&(tile[:,:,3]<247)
  print(n,round(err.mean(),3),round(err[band].mean(),3),flush=True)
  save(Q/f'fire_{n}.jpg',np.vstack([ref,q]))
if __name__=='__main__':
 ids=[int(n) for n in sys.argv[1:] if n.isdigit()] or SWEEP
 if 'measure' in sys.argv:capture(ids)
 if 'compare' in sys.argv:proof(ids,'finish' in sys.argv)
