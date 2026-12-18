"""Broad, independently animated beams behind the type. 16 x 16 px light cells.
The transparency solve uses only low-frequency averages. It cannot store a
letter, an outline of hair or a brick. All those remain editable paths."""
from .masks import *
LAMP=A/'light';LAMP.mkdir(exist_ok=True)
def setup_scene(waves=('clouds','masonry','traveller')):
 return Scene([D/(q+'.json') for q in waves],origin=132,h=816,bg=9)
def veil(a,b):
 a=a.astype('float32')
 b=np.clip(b,0.,250.).astype('float32')
 dif=b-a
 phase=np.maximum(dif/(256.-a),-dif/np.maximum(a,1.)).max(2)
 opacity=unit(phase*1.07+.008)
 light=a+dif/np.maximum(.005,opacity[...,None])
 return np.dstack((u8(light),u8(255.*opacity)))
def scaled(w,ratio=4):
 return c.resize(w,None,fx=ratio,fy=ratio,interpolation=c.INTER_CUBIC)
def colors(a,b,dim=(120,51),sigma=.44):
 return grid(a,b,dim,sigma)
def solve(n,sc):
 bg=sc.render(n)
 q=frame(n)
 # Exclude all words and their bloom as well as moving edges. Avoid measuring
 # hot lamps and the highest contrast edge against the closed curtain.
 block=expand(rectmask(n),11)
 block[:3]=1;block[-3:]=1
 border=int(curtain(n))
 if 0<border<816:block[border-2:border+3]=1
 mark=np.zeros_like(block)
 if n<4884:
  alpha=body(n)
  mark=(alpha>=249)
  block|=expand((alpha>8)&(alpha<245),4)
  block|=expand(c.morphologyEx(wallsky(n),c.MORPH_GRADIENT,np.ones((4,4),'uint8'))>8,5)
  block|=(bg[:,:,2].astype('float32')-bg[:,:,1]>32.)&(wallsky(n)>246)
 # These two soft light fields are independent of the detail of the subject.
 # Sufficient resolution in the orange flare without accidentally tracing letters.
 a=bg.astype('float32')
 d=q.astype('float32')-a
 weight=(~block).astype('float32')
 weight*=1.-.93*ease(np.abs(d).max(2),127.,169.)
 weight*=1.-.93*ease(np.min(d,axis=2)*(-1.),27.,60.)
 weight*=1.-.965*ease(d[:,:,0],49.,73.)
 # A broad field of highlights that remain continuous across the silhouette.
 light=colors(d,weight)
 # In the last close-up, the lower beam has a narrow edge in the diagonal folds.
 # A second pass gives highest confidence to samples near this exposure.
 estimated=c.resize(light,(1920,816),interpolation=c.INTER_CUBIC)
 reject=(np.abs(estimated-d)).max(2)
 w=weight*(1.-.92*ease(reject,10.,31.))
 diff=colors(d,w,sigma=.45)
 zero=colors(a,w,sigma=.64)
 pack=veil(scaled(zero),scaled(zero+diff))
 return bg,c.copyMakeBorder(pack,1,1,1,1,c.BORDER_REPLICATE),diff
def make(seq):
 sc=setup_scene()
 codes=[];stats=[];out=[]
 st=Stack(D,4811,4894)
 for n in seq:
  bg,pack,cell=solve(n,sc)
  codes.append(cell)
  save(LAMP/f'glass_{n}.png',pack)
  if n in (4811,4828,4837,4845,4855,4858,4864,4870,4874,4877,4880,4882,4884,4886,4889,4892):
   a=bg.copy()
   draw(a,pack,[-5.5,-129.5,4.,1.,0.])
   save(S/f'lit_{n}.jpg',a)
   im=frame(n);err=c.absdiff(a,im)
   active=~expand(rectmask(n),8)
   q=err[active]
   print(n,round(float(q.mean()),3),np.percentile(q,[95,99]),flush=True)
   stats.append([n,q.mean(),*np.percentile(q,[95,99])])
   out.append(fit(np.hstack([im,a]),.235))
 if len(seq)==84:
  np.savez_compressed(D/'lamp.npz',delta=np.array(codes).astype('float16'))
  np.savetxt(S/'lamp.csv',np.array(stats),delimiter=',',fmt='%.5f')
  for n in seq:st.still(f'Glass_{n}',LAMP/f'glass_{n}.png',29,n,n,-5.5,-5.5,s=4.)
  st.dump('light.json')
 if out:save(S/'light.jpg',np.vstack(out))
def revise(a,b):
 # Partial rebuild when changing the motion rig. Recompute the colour field
 # wherever the hold-out altered the measurement of the beam.
 sc=setup_scene()
 delta=np.load(D/'lamp.npz')['delta']
 for n in range(a,b):
  bg,pack,cell=solve(n,sc)
  delta[n-4811]=cell
  save(LAMP/f'glass_{n}.png',pack)
  if n%5==0:print(n,flush=True)
 np.savez_compressed(D/'lamp.npz',delta=delta)
if __name__=='__main__':
 if 'revise' in sys.argv:revise(int(sys.argv[2]),int(sys.argv[3]))
 else:make(list(map(int,sys.argv[1:])) or range(4811,4895))
