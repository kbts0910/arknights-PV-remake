"""Animated lens focus and per-channel exposure on each pigment plane."""
from portrait import *
from math import ceil
from functools import lru_cache
BORD=D/'lens'
LAMP=D/'twilight'
# A used frame is held as one complete exposure including its grade.
FOCUS=[(1716,1716,14.3),(1717,1717,9.45),(1718,1718,6.15),(1719,1719,4.05),(1720,1720,2.65),
 (1721,1721,1.76),(1722,1722,1.19),(1723,1724,.87),(1725,1727,.55)]
TINT=[1770,1779,1785,1790,1795,1802]
def lens(pic,sigma):
 # Work on premultiplied colour. Pad y and x to account for the lens footprint.
 h,w=pic.shape[:2]
 step=int(max(1,round(sigma*.62)))
 pad=ceil(sigma*3.5)
 f=pic.astype('float32')
 f[:,:,:3]*=f[:,:,3:]/255.
 f=c.copyMakeBorder(f,pad,pad+(-(h+2*pad))%step,pad,pad+(-(w+2*pad))%step,c.BORDER_CONSTANT)
 if step>1:f=c.resize(f,(f.shape[1]//step,f.shape[0]//step),interpolation=c.INTER_AREA)
 rgb=c.GaussianBlur(f,(0,0),max(.36,sigma/step-.058))
 rgb[:,:,:3]*=255./np.maximum(rgb[:,:,3:],.025)
 return u8(rgb),pad+(step-1)/2.,step
def tone(n):
 coeffs=np.load(R/'curves.npz')[str(n)].copy()
 t=np.arange(32)*8+4.
 out=[]
 for i in range(3):
  f=coeffs[i]
  f[:4]=np.interp(t[:4],[4,36],[7.8,f[4]])
  f[-1]=max(f[-2],min(f[-2]+(f[-2]-f[-3]),f[-1]))
  r=np.interp(np.arange(256),t,np.maximum.accumulate(f))
  out.append(u8(r))
 return np.stack(out,axis=1)
@lru_cache
def charts(n):
 table=tone(n)
 return np.column_stack([table,np.arange(256,dtype='uint8')]).reshape((256,1,4))
def motion_keys(first,last,x,y,s=1.,opacity=lambda n:1.):
 return [[n,x+points(n)[0],y+points(n)[1],s,opacity(hold(n)),0] for n in range(first,last+1)]
def fade(n):
 return np.interp(hold(n),[1802,1803,1804,1805,1806,1808,1809,1810,1811,1812,1813,1814],[0,.17,.36,.51,.647,.739,.81,.87,.919,.96,.98,1.])
def optics(st):
 for obj in json.loads((ART/'portrait.json').read_text())['layers']:
  name,x,y,z=obj['name'],obj['keys'][0][1],obj['keys'][0][2]+256,obj['z']
  pic=read(ROOT/obj['file'])
  # Exclude hidden colour when saving the grade variants.
  pic[pic[:,:,3]==0]=0
  for first,last,r in FOCUS:
   tex,pad,s=lens(pic,r)
   label=name+'Lens'+str(first)
   f=save(BORD/(label+'.png'),tex)
   st.track(label,f,z,motion_keys(first,last,x-pad,y-pad,s))
  st.track(name,obj['file'],z,motion_keys(1728,TINT[1]-1,x,y))
  for i,n in enumerate(TINT[1:]):
   first=TINT[i]+1
   last=TINT[i+2]-1 if i+2<len(TINT) else 1813
   label=name+'Grade'+str(n)
   def opacity(t):
    q=t-TINT[i]-int(TINT[i]<1783 and t>1783)
    k=n-TINT[i]-int(TINT[i]<1783<n)
    return min(1.,q/k)
   graded=c.LUT(pic,charts(n))
   path=save(LAMP/(label+'.png'),graded)
   st.track(label,path,z+.0001*(i+1),motion_keys(first,last,x,y,1,opacity))
def gate(st):
 # Characteristic diffuse reflected light above and below the illustration.
 # Sample just the vertical profile and broad lateral tint, interpolating
 # continuously from cold slate to the pale central paper.
 sample=shot(1740)
 profiles=np.loadtxt(R/'beats.csv',delimiter=',')[:,[9,11]]
 for j,(y,panel) in enumerate([(0,sample[:132]),(948,sample[948:][::-1])]):
  dark=np.full(panel.shape,8,'uint8')
  st.still(['TopRebate','BottomRebate'][j],dark,300+j,1716,1813,0,y)
  measure=c.resize(panel.astype('float32'),(52,132),interpolation=c.INTER_AREA)
  measure=c.GaussianBlur(measure,(5,1),1.05)
  measure=measure-8.
  tone=c.resize(measure,(1920,132),interpolation=c.INTER_CUBIC)*1.16
  low=u8(np.maximum(tone+8.,6))
  if j:low=low[::-1]
  keys=[]
  for n in range(1716,1814):
   p=(profiles[hold(n)-1714,j]-8.)/(profiles[1740-1714,j]-8.)/1.16
   keys.append([n,0,y,1,float(unit(p)),0])
  st.track(['NorthHalo','SouthHalo'][j],low,303+j,keys)
def build():
 st=Stack(D,BEGIN,END,0,(1920,1080))
 st.still('MidnightPage',np.full((16,24,3),8,np.uint8),-16,BEGIN,END,0,0,s=88)
 optics(st)
 gate(st)
 st.track('FadePaper',np.full((16,24,3),8,np.uint8),296,[[n,0,0,88,fade(n),0] for n in range(1803,1815)])
 st.dump('negative.json')
 print(len(st.layers),'brush and lens layers')
if __name__=='__main__':build()
