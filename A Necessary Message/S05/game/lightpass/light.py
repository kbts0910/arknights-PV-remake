"""Independent reflected light from the first flash of each large title.
The planes are lit before the existing halo and lettering are composited.
Global coordinates are relative to the 1920 x 1080 camera, with a 132-line
upper margin. All output remains in this directory.
"""
from pathlib import Path
import sys,time,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from Studio.source import *
from Studio.layers import Scene,Stack,draw,textures
c.setNumThreads(1)
Z=154.
N0,N1=1898,1930
FLASH=[1901,1922]
CROP=np.s_[132:948,:]
# A combined parent manifest can already include this pass. Remove its
# entries for the unlit comparison so the pulse is never counted twice.
BASE={'layers':[o for o in json.loads((D.parent/'layers.json').read_text(encoding='utf-8-sig'))['layers'] if not o['file'].replace('\\','/').startswith('S05/game/lightpass/')]}
GAME=Scene([BASE],0,1080)
def pass_through(n,low=0.,high=999.,seed=0):
 canvas=np.full((1080,1920,3),seed,'uint8') if not isinstance(seed,np.ndarray) else seed.copy()
 for obj,p in GAME.byframe[n]:
  if low<=obj['z']<high and p[3]>.0001:
   draw(canvas,textures.get(obj['file']),p,0)
 return canvas
def screen(n):
 back=pass_through(n,high=Z)
 before=pass_through(n,low=Z,seed=back)
 black=pass_through(n,low=Z)
 white=pass_through(n,low=Z,seed=255)
 tau=(white[CROP][:,:,1].astype('float32')-black[CROP][:,:,1])*(1./255.)
 words=pass_through(n,low=156.)
 return back[CROP],before,tau,words[CROP][:,:,1]
def luma(a):
 return a[:,:,0]*.0722+a[:,:,1]*.7152+a[:,:,2]*.2126
def tiny(a,w=320,h=136):return c.resize(a,(w,h),interpolation=c.INTER_AREA)
def mean(a):
 return np.array(c.mean(a)[:a.shape[-1]])
# Long, horizontal light scatter. Distinct curves are needed for the upper
# and lower title. Only broad optical intensities are fitted below. Letter
# strokes and individual stones never enter the new transparent planes.
BGR_BLUE=np.float32([246.,193.,132.])
BGR_WARM=np.float32([141.,204.,251.])
ROW_CURVE={
 1901:([132,165,209,232,250,278,336,380,459,490,505,524,540,558,571,948],[.86,.81,.61,.64,.74,.94,1.,1.,1.,.95,.81,.47,.21,.016,0.,0.]),
 1922:([132,426,454,462,470,484,497,511,529,555,603,663,890,913,928,944,948],[0.,0.,0.,.04,.68,.99,.98,.78,.65,.78,.94,1.,1.,1.,.66,.24,.16])}
def envelope(n,y):return np.interp(y,*ROW_CURVE[n]).astype('float32')
def plane_fit(n,source,back,before,tau):
 # Project a warm reflected ray and a cooler scattering ray onto the
 # active canvas. Signal is attenuated by the independently animated
 # white foreground, never painted over that foreground.
 box=(960,408)
 def half(a):return c.resize(a,box,interpolation=c.INTER_AREA).astype('float32')
 b=half(back);target=half(source)-half(before)
 t=half(tau)
 y=np.arange(408,dtype='float32')*2.+132.5
 f=envelope(n,y)[:,None]
 visible=t*f
 directions=[visible[:,:,None]*(h-b) for h in (BGR_BLUE,BGR_WARM)]
 u,v=directions
 def s(a,b):return np.sum(a*b,2)
 xx,xy,yy,px,py=[s(a,b) for a,b in [(u,u),(u,v),(v,v),(u,target),(v,target)]]
 # Directional response is slowly varying. A 40-by-34 fit does not
 # resolve the white typography or the stone detail. The fixed centres
 # correspond to 48 x 24 display pixels.
 def average(matrix):
  return c.GaussianBlur(tiny(matrix,40,34),(9,7),1.08,sigmaY=.96)
 def expand(a):return c.resize(a,box,interpolation=c.INTER_CUBIC)
 visibility=np.minimum(t*1.4,1.)*(.28+.72*np.minimum(t*t*1.3,1.))
 weight=visibility.copy()
 for iteration in range(4):
  a,h,d,m,r=[average(weight*z) for z in [xx,xy,yy,px,py]]
  # A weak prior carries through fully covered regions. A nonnegative
  # two-component solution avoids adding black contamination.
  reg=102.+(a+d)*.0039
  a+=reg;d+=reg
  m+=reg*.093;r+=reg*.041
  det=np.maximum(a*d-h*h,1.)
  blue=(m*d-r*h)/det
  warm=(r*a-m*h)/det
  rb,rg=blue<0.,warm<0.
  blue=np.maximum(np.where(rg,m/a,blue),0.)
  warm=np.maximum(np.where(rb,r/d,warm),0.)
  scale=np.minimum(1.,.37/np.maximum(.001,blue+warm))
  blue*=scale;warm*=scale
  simulation=expand(blue)[:,:,None]*u+expand(warm)[:,:,None]*v
  departure=np.abs(target-simulation).max(2)
  weight=visibility/(1.+(departure/[61.,43.,35.,32.][iteration])**2)
 return blue,warm
def patches(n,blue,warm,control):
 def render(grid,gain):
  y=np.arange(132,948,dtype='float32')
  p=c.resize(grid,(1920,816),interpolation=c.INTER_CUBIC)
  return unit(np.maximum(0.,p)*envelope(n,y)[:,None]*gain)
 p=render(blue,control['scatter']);q=render(warm,control['reflection'])
 # Match the linear two-colour model with ordinary straight-alpha over.
 p=unit(p/np.maximum(.001,1.-q))
 for name,k,col,z in [('IceScatter',p,BGR_BLUE,153.6),('BrassReflection',q,BGR_WARM,154.)]:
  alpha=u8(k*255.)
  x,y,w,h=c.boundingRect(alpha)
  if w<=0 or h<=0:continue
  data=np.empty((h,w,4),'uint8')
  data[:,:,:3]=col.astype('uint8')
  data[:,:,3]=alpha[y:y+h,x:x+w]
  yield name+'_'+str(n),data,z,x,y+132
 # A soft warm reflection from the left stone catches both light pulses.
 # The dimensions are given in full-size pixels, measured from the upper
 # left corner of the frame. The third plane is independent of the spill.
 x,y,a,b,s=control['ellipse']
 v,u=np.indices((816,1920),'float32')
 u-=x;v+=132.-y
 mask=np.exp(-.5*((u/a)**2+((v-u*s)/b)**2))
 alpha=u8(255.*control['accent']*mask)
 x0,y0,w,h=c.boundingRect(alpha)
 if w>0 and h>0:
  data=np.empty((h,w,4),'uint8')
  data[:,:,:3]=[170,215,255]
  data[:,:,3]=alpha[y0:y0+h,x0:x0+w]
  yield 'StoneLight_'+str(n),data,154.4,x0,y0+132
def measure():
 for n,src in grab(FLASH,False):
  back,base,tau,words=screen(n)
  b,w=plane_fit(n,src[CROP],back,base[CROP],tau)
  np.savez_compressed(D/f'field_{n}.npz',cool=b,warm=w)
def build():
 controls=json.loads((D/'controls.json').read_text(encoding='utf-8-sig'))
 st=Stack(D,N0,N1,0,(1920,1080))
 for n in FLASH:
  curves=np.load(D/f'field_{n}.npz')
  for key,p,z,x,y in patches(n,curves['cool'],curves['warm'],controls[str(n)]):
   assert y>=132 and y+p.shape[0]<=948
   st.still(key,p,z,n,n,int(x),int(y))
 st.dump()
 print('Fitted lights',len(st.layers),flush=True)
def plate(n,ref,old,new):
 # Three full views, no cut through the subject.
 deck=[]
 for title,p in [('REFERENCE',ref),('ORIGINAL RENDER',old),('RELIT',new)]:
  t=c.copyMakeBorder(p,40,0,0,0,c.BORDER_CONSTANT,value=(24,23,22))
  c.putText(t,f'F{n}    {n/25:.2f} s     {title}',(14,28),0,.72,(216,220,227),1,c.LINE_AA)
  deck.append(t)
 save(D/f'compare_{n}.jpg',np.vstack(deck))
def verify():
 refit=Scene([BASE,D/'layers.json'],0,1080)
 stats=[]
 last=None
 for n,src in grab(range(N0,N1+1),False):
  old=GAME.render(n)
  if n in FLASH:
   new=refit.render(n)
   matte=pass_through(n,low=156.)
   # The white cores of the matte and the masked areas must stay exact.
   protected=matte[:,:,1]>=249
   changed=c.absdiff(new,old)
   margin=max(int(changed[:132].max()),int(changed[948:].max()))
   assert margin==0
   count=int(protected.sum())
   assert count>100000 and changed[protected].max()==0
   plate(n,src,old,new)
  else:
   # No new layer is active on the hold frames or on any other exposure.
   assert len(refit.byframe[n])==len(GAME.byframe[n])
   new=old
   count=margin=0
  a,b,d=(q[CROP] for q in (src,old,new))
  means=[float(v@np.float64([.0722,.7152,.2126])) for v in (mean(q) for q in (a,b,d))]
  diffs=[float(c.absdiff(a,q).mean()) for q in (b,d)]
  motion=[0.,0.,0.] if last is None else [float(c.absdiff(p,q).mean()) for p,q in zip(last,(a,b,d))]
  stats.append([n,*means,*diffs,*motion,count,margin])
  if n in FLASH or n-1 in FLASH:print(n,np.round(stats[-1],3).tolist(),flush=True)
  last=(a,b,d)
 np.savetxt(D/'verification.csv',np.array(stats),fmt='%.6f',delimiter=',',comments='',header='n,ref_y,old_y,new_y,old_mae,new_mae,ref_motion,old_motion,new_motion,protected_pixels,margin_peak')
 unchanged=np.array([p for p in stats if p[0] not in FLASH])
 print('Worst untouched brightness error',max(abs(unchanged[:,1]-unchanged[:,2])),flush=True)
 print('Verified',len(stats),'consecutive exposures',flush=True)
if __name__=='__main__':
 if 'measure' in sys.argv:measure()
 if 'verify' not in sys.argv:build()
 verify()
