"""The thin ink ribbon running across the shoulder is visible in discontinuous
strokes. Detect only the colour dip perpendicular to the fibre. Limit to the
pennant's own path. Expose the warm reverse side over the front shoulder."""
from .forms import *
from scipy.ndimage import maximum_filter1d
def area(shape):return c.dilate(shape,np.ones((3,3),'uint8'))
@lru_cache(1)
def outline():
 return np.maximum.reduce([raster(vertices(label)) for label in LEVELS])
def approx(n):
 # Solve along image x. For distant tips the visible stroke loses width,
 # breaks and then takes up again further along the curve.
 x=np.float32([50,58,66,74,81,105,122,135,145,155,165,175,185,197,209,222,232])
 y1=np.float32([110,98,96,99,99,98,90,77,76,77,80,84,87,88,88,85,83])
 y2=np.float32([109,97,94,96,96,96,91,85,80,76,74,73,74,76,80,84,86])
 y3=np.float32([98,93,91,91,91,91,93,94,93,89,83,75,66,61,59,60,63])
 frames=np.array([4910,4919,4937,4950,4962,4971,4987,4996,5004,5013,5033,5043,5054,5062,5072,5082,5092,5101,5113])
 phases=np.array([0.,.1,1.,1.,1.5,2.,1.13,.64,.32,0.,.3,.9,1.,1.,1.36,1.95,2.,1.7,1.37])
 t=curve(frames,phases)(max(n,4910))
 a=y1+(y2-y1)*min(t,1.)+(y3-y2)*max(0.,t-1.)
 return np.array(curve(x,a)(np.arange(W)),dtype='float32')
def negative(q):
 p=(q[:,:,2]*.53+q[:,:,1]*.47).astype('float32')
 # A dark stroke must be bounded on both sides by higher values.
 # Close only along the vertical normal to reject banded mountain texture.
 g=c.morphologyEx(p,c.MORPH_CLOSE,np.ones((10,1),'uint8'))
 base=c.GaussianBlur(g,(3,3),.6)
 atr=unit((base-p-5.5)/np.maximum(base-40.,33.))
 return np.where((p>1)&(base>85.),atr,0.)
def positive(q):
 # Line of reflected red inside the shoulder contour. It can be quite faint.
 p=q[:,:,2].astype('float32')
 d=c.morphologyEx(p,c.MORPH_OPEN,np.ones((7,1),'uint8'))
 return unit((p-d-3.85)/104.)
def seek(n):
 q=aligned()[n-START].copy()
 x,y=grid()
 shape=outline()
 path=approx(n)
 full=negative(q)
 full*=ease(area(shape),.67,.04)
 right=full*ease(x,128.,136.)*ease(x,236.,223.)*ease(y,42.,55.)*ease(y,102.,96.)
 # Reject specks unrelated to the sweep. Use a dynamic programme in a
 # path corridor, following the strongest line with a bounded change of slope.
 lo,hi=132,235
 scores=c.GaussianBlur(right,(3,3),.65)-.00026*(y-path[None,:])**2
 cost=np.zeros(H,dtype='float32')
 trail=[]
 for t in range(lo,hi):
  steps=np.arange(-2,3)
  delta=path[t+1]-path[t]
  choice=np.stack([np.roll(cost,j)-.046*(j-delta)**2 for j in steps])
  i=np.argmax(choice,axis=0)
  cost=choice.max(axis=0)+scores[:,t]
  trail.append(steps[i])
 line=np.zeros(hi-lo,'float32')
 v=np.argmax(cost)
 for j in reversed(range(hi-lo)):
  line[j]=v;v-=trail[j][v]
 path[lo:hi]=gaussian_filter1d(line,1.13)
 right*=ease(abs(y-path[None,:]),5.1,2.1)
 right*=ease(c.GaussianBlur(right,(7,3),1.2),.022,.08)
 right=unit(right*1.055)
 left=full*ease(x,45.,55.)*ease(x,75.,70.)*ease(y,81.,88.)*ease(y,115.,101.)
 left*=ease(abs(y-path[None,:]),13.,7.)
 left*=ease(c.GaussianBlur(left,(5,3),1.05),.013,.055)
 pink=positive(q)*ease(x,63.,76.)*ease(x,144.,124.)*ease(y,69.,81.)*ease(y,113.,104.)
 pink*=ease(c.erode(shape,np.ones((5,5),'uint8')),.5,.96)
 pink*=ease(abs(y-path[None,:]),19.,11.)
 pink*=ease(c.GaussianBlur(pink,(7,5),1.13),.009,.038)
 return left,right,pink,path
def assemble():
 st=Stack(D,START,END-1)
 view=[];samples=[]
 for n in range(4905,END):
  left,right,pink,path=seek(max(4911,n))
  samples.append(path)
  register(st,f'Trailer_{n}',7.95,[31.,24.,31.],right,[n],.0,kind='wind')
  register(st,f'Loop_{n}',7.94,[29.,18.,26.],left,[n],.0,kind='wind')
  register(st,f'Carmine_{n}',7.96,[78.,87.,144.],pink,[n],.0,kind='wind')
  if n%6==3:
   q=aligned()[n-START].copy()
   shot=q.copy();shot[:]=[90,154,221]
   shot=u8(shot.astype('float32')*(1.-outline()[:,:,None])+np.float32([36,32,33])*outline()[:,:,None])
   for k,col in [(left+right,[31.,24.,31.]),(pink,[78.,87.,144.])]:
    shot=u8(shot*(1.-k[:,:,None])+np.float32(col)*k[:,:,None])
   tile=np.vstack([q[40:121,41:241],shot[40:121,41:241]])
   c.putText(tile,str(n),(0,14),0,.41,(97,135,250),1,c.LINE_AA)
   view.append(tile)
   print(n,float(right.sum()).__round__(2),float(left.sum()).__round__(2),float(pink.sum()).__round__(2),path[145:223:15],flush=True)
 st.dump('fibre.json')
 np.savez_compressed(D/'trails.npz',y=np.array(samples),x=np.arange(W),frames=np.arange(4905,END))
 for i in range(0,len(view),15):
  p=view[i:i+15]
  p.extend([np.zeros_like(p[0])]*(-len(p)%5))
  save(S/('wisps_'+str(i)+'.jpg'),np.vstack([np.hstack(p[j:j+5]) for j in range(0,len(p),5)]))
if __name__=='__main__':
 assemble()
 test()
