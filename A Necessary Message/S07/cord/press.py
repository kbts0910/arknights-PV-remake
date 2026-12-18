"""Build the optical passes, gate and timing for the red knot."""
from .erosion import *
from Studio.layers import state
from .player import render
LENS=D/'lens'
def margin():
 s=Stack(D/'margin',2689,2868,0,(1920,1080))
 ns=[2689,2694,2702,2711,2719,2727,2736,2743,2751,2760,2767,2775,2785,2793,2801,2809,2817,2825,2834,2842,2850,2859,2868]
 for i,(n,src) in enumerate(grab(ns,False)):
  for j,(y,v) in enumerate([(0,src[:132]),(948,src[948:])]):
   # Sample from the margin only. The shallow falloff is perpendicular to
   # the gate. Horizontal spill varies slowly with the area of white paper.
   grain=c.resize(v,(36,26),interpolation=c.INTER_AREA)
   smoothed=c.GaussianBlur(grain,(5,3),.84,sigmaY=.32)
   a=c.resize(smoothed,(1920,132),interpolation=c.INTER_CUBIC)
   a[131 if j==0 else 0]=u8(a[131 if j==0 else 0]*.92)
   start=ns[max(0,i-1)];end=ns[min(len(ns)-1,i+1)]
   frames=[k for k in range(start,end+1) if k in [n,start,end] or step(k)==step(k+1) or step(k)==step(k-1)]
   def opacity(k):return min(1.,(step(k)-step(start))/max(1,step(n)-step(start))) if i else 1.
   s.track(('North_' if not j else 'South_')+str(n),a,409.+i*.001,[[k,0,y,1.,opacity(k),0.] for k in frames])
 s.dump()
def show(n):
 layers=[D/'paper_stack.json',BANK/'layers.json',J/'layers.json']
 return Scene(layers).render(n)
def crop(s,n,name,image,z):
 x,y,w,h=c.boundingRect(image[:,:,3])
 if w and h:s.still(f'{name}_{n}',image[y:y+h,x:x+w],z,n,n+int(n==2685),x=x,y=y)
def west(n):
 y,x=np.indices((816,1920),'float32')
 hot=423.-(n-2872)*249.
 up=.37 if n in (2870,2871) else .45
 # Wide glow cast on the blue canopy by the retreating strip.
 radial=np.sqrt(((x-243.)/432.)**2+((y-hot-.093*(x-243.))/278.)**2)
 a=(1.-ease(radial,.39,1.05))*up
 q=np.empty((816,1920,3),np.uint8);q[:]=([173,193,244] if n<=2871 else [156,175,249])
 return np.dstack([q,u8(a*255.)])
def warm_only():
 a=json.loads((LENS/'layers.json').read_text())
 s=Stack(LENS,2683,2875)
 s.layers=[l for l in a['layers'] if not l['name'].startswith('West_')]
 for n in range(2870,2875):crop(s,n,'West',west(n),259)
 s.dump()
def optics():
 s=Stack(LENS,2683,2875)
 q=Stack(D,2683,2875)
 q.still('Paper',D/'paper.png',260)
 q.dump('paper_stack.json')
 art=Scene([D/'paper_stack.json',BANK/'layers.json',J/'layers.json'])
 for n in SWEEP:
  if n in (2683,2684,2685,2687):
   u=np.full((816,1920,3),0,np.uint8)
   v=bloom(n,u)
   light=np.empty_like(u);light[:]=[149,175,245]
   crop(s,n,'Warmth',np.dstack([light,u8(v[:,:,2]*1.04)]),258)
  if n in (2683,2684,2685,2687,2688):
   blue=np.empty((816,1920,3),'uint8')
   blue[:]=[219,241,253]
   crop(s,n,'Reflected',np.dstack([blue,u8(gleam(n)*255.)]),259)
  if 2870<=n<=2874:crop(s,n,'West',west(n),259)
  # In the twelve optical transitions only, group the developed artwork
  # behind a separate, translucent brush passing close to the camera.
  h,wa,wb,r,b,g,red,glow=developed(n)
  t=(np.arange(816,dtype='float32')[:,None]-h[None])*(1. if previous(n) else -1.)
  A,L,col=profile(t,wa,wb,r,b,g,red,glow)
  # A*L = paper contribution. Lens goes on last with A*(1-L).
  brush=mirror(np.dstack((u8(col),u8(A*(1.-L)*255.))),n)
  underneath=unit(A*L/np.maximum(1.-A*(1.-L),1.e-6))
  paper_layer=np.dstack([art.render(n),mirror(u8(underneath*255.),n)])
  if n==2689:
   sky=under(n,False)
   # Only the triangular cap of sky above the lens is ever visible.
   v=np.zeros_like(A,'uint8');v[(A<.999)]=255
   v=c.dilate(v,np.ones((11,11),'uint8'))
   crop(s,n,'Sky',np.dstack([sky,v]),257)
  brush[brush[:,:,3]==0]=0;paper_layer[paper_layer[:,:,3]==0]=0
  crop(s,n,'Scroll',paper_layer,320)
  crop(s,n,'Lens',brush,346)
  print('expose',n,len(s.layers),flush=True)
 s.dump()
def join():
 s=Stack(D,2683,2875)
 s.still('Ivory',D/'paper.png',260,2690,2869)
 for loc in [BANK,J,LENS,D/'margin']:
  t=json.loads((loc/'layers.json').read_text())
  for layer in t['layers']:
   if loc in (BANK,J) and not 2690<=layer['keys'][0][0]<=2869:continue
   s.layers.append(layer)
 s.layers.sort(key=lambda l:l['z'])
 s.dump()
 print(len(s.layers),'tracks',flush=True)
def qa():
 stats=[];last=None
 for n,original in grab(range(2683,2876),False):
  if n<=2688:
   from Studio.edit import project
   base=project('S07/hood').render(n)
  else:base=None
  if n>=2869:
   from Studio.edit import image
   if not (ROOT/'S08/letter/layers.json').exists():break
   q=image(n)
  else:q=render(n,base)
  a=original[132:948];b=q[132:948]
  err=c.absdiff(a,b)
  if last is not None:
   motion=c.absdiff(q,last)
   delta=motion.mean()
   stop=(step(n)==step(n-1))
   if stop:assert motion.max()==0,(n,motion.max())
  else:delta=0.
  spill=((a[:,:,0]>214)&(b[:,:,0]<126)).sum()
  holes=((a[:,:,0]<126)&(b[:,:,0]>214)).sum()
  stats.append((n,c.absdiff(original,q).mean(),err.mean(),spill,holes,delta))
  if n%20==0:print('check',n,stats[-1][1:3],flush=True)
  last=q
  if n in (2683,2684,2685,2687,2688,2689,2691,2721,2737,2749,2771,2786,2815,2820,2838,2842,2855,2856,2865,2868,2871,2873,2875):
   save(Q/f'gate_{n}.jpg',fit(np.vstack((original,q)),.66))
 arr=np.array(stats)
 vis=arr[(arr[:,0]>=2690)&(arr[:,0]<2869)]
 print('mean',np.round(arr.mean(0),3),'clean',np.round(vis.mean(0),3),'worst',vis[vis[:,2].argmax()],flush=True)
 print('spills',vis[vis[:,3].argmax()],'holes',vis[vis[:,4].argmax()],flush=True)
 np.savetxt(Q/'review.csv',arr,delimiter=',',header='frame,mae,active_mae,spill,holes,motion',fmt='%.5f')
if __name__=='__main__':
 if 'gate' in sys.argv:margin()
 if 'lens' in sys.argv:optics()
 if 'west' in sys.argv:warm_only()
 if 'pack' in sys.argv:join()
 if 'check' in sys.argv:qa()
