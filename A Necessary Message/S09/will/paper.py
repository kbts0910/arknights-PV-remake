"""A paper light box in front of a four-coefficient lens vignette."""
from atlas import *
LIGHTS=(3549,3551,3555,3566,3576,3584,3586,3587,3588,3595,3618,3630,3634,3636,3637,3639,3641,3643,3645,3646,3647,3648,3649,3650,3651,3652,3653,3654,3655,3656,3657,3658,3659,3660,3661)
LAST=3660
def exposure(n,keys,end=LAST):
 # A rising plate stays on top until the next has attained full weight.
 i=keys.index(n)
 a=keys[max(i-1,0)]
 b=keys[i+1] if i+1<len(keys) else end
 if b==n+1:b=n
 else:b-=int(i+1<len(keys))
 b=max(n,b)
 if a+1==n:a=n
 for t in range(a,b+1):
  weight=1. if t>=n else (tick(t)-tick(a))/max(1,tick(n)-tick(a))
  yield t,float(clip(weight))
def fixed(n,keys,x=0,y=0,s=1,end=LAST):
 return [key(t,x,y,s,w) for t,w in exposure(n,keys,end)]
def boxlight(x,y):
 u=(x-959.5)/959.5;v=(y-539.5)/407.5
 a=u**2;b=v**2
 hard=np.exp(-16.*(1.-np.abs(v)))
 return np.stack([np.ones_like(u),a,a**3,a**8,b,b*b,a*b,a**8*b,v*b,u*a,hard,hard*a],axis=-1)
def screen(n,v):
 x,y=rectmap((0,132,1920,948))
 x=x[3::7,3::7];y=y[3::7,3::7]
 invm=inv(camera(n))
 X=invm[0,0]*x+invm[0,2]
 Y=invm[1,1]*y+invm[1,2]
 clean=(X<284)|(X>1536)|((X<740)&(Y>843))|((X>1278)&(Y>750))|((X<417)&(Y<439))
 # Use the two margins to control the penumbra. Add the open spaces
 # under the V to pin illumination in the centre of the image.
 clean&=~((Y>724)&(Y<887)&(X<121))
 clean&=~((x>1200)&(y>510)&(y<562))
 if n<3588:
  bad=occlusion(n,v)[135:948:7,3::7]
  clean&=(bad==0)
  if n in (3550,3551,3586,3587):clean&=(y<518)|(y>758)
 q=boxlight(x[clean],y[clean]).astype(float)
 rgb=v[135:948:7,3::7][clean].astype(float)
 m=np.median(rgb,axis=0)
 base=np.exp(-(np.max(abs(rgb-m),1)/43.)**2)
 z=base.copy()
 prior=np.eye(q.shape[-1])*.003
 for j in range(6):
  normal=q.T@(z[:,None]*q)
  coeff=np.linalg.solve(normal+prior,q.T@(z[:,None]*rgb))
  residual=np.mean(abs(q@coeff-rgb),axis=1)
  z=base/(1.+(residual/max(1.8,10.-j*2.4))**2)
 return coeff,np.percentile(residual,[50,90,98])
def paper_grid(step=3):
 x,y=np.meshgrid(np.arange(0,1920,step,dtype=U),np.arange(132,948,step,dtype=U))
 return boxlight(x,y)
def make():
 p=Plan()
 surf=paper_grid()
 bank={}
 rng=np.random.default_rng(41083)
 grain=(dotfield(rng,(640,272),1)*.58+dotfield(rng,(640,272),7)*.27)[:,:,None]
 for n,v in grab(LIGHTS):
  curve0,res=screen(n,v)
  bank[str(n)]=curve0
  paper=surf@curve0.astype(U)
  paper=u8(paper+grain*fade(paper,8.,170.))
  if n==3661:paper[:]=9
  name='Paper.%d'%n
  ref=save(name,paper)
  p.place(name,ref,1.+LIGHTS.index(n)*.0025,fixed(n,LIGHTS,0,132,3.,END),role='paper')
  print(n,'paper P',np.round(res,1),paper[150,313].tolist(),flush=True)
 np.savez_compressed(str(QA/'paper.npz'),**bank)
 margins(p)
 p.finish('paper')
def margins(p):
 mask=np.zeros((132,W,3),np.uint8)
 ref=save('Black',mask)
 p.expose('Matte.Top',ref,22.,START,END,role='matte')
 p.expose('Matte.Bottom',ref,22.,START,END,0,948,role='matte')
 data=np.vstack([np.loadtxt(str(QA/('rim%d.csv'%n)),delimiter=',') for n in (3549,3605)])
 for j,y in ((0,130),(1,948)):
  # A two-line shutter lip. Horizontal mean is deliberately used to avoid
  # copying the image content below or above it.
  for i,n in enumerate(LIGHTS):
   vals=data[data[:,0]==n,1:].reshape(4,3)[2*j:2*j+2]
   edge=np.broadcast_to(u8(vals[:,None]),(2,W,3))
   name=('Fringe.Top.' if not j else 'Fringe.Bottom.')+str(n)
   p.place(name,save(name,edge),22.22+i*.002,fixed(n,LIGHTS,0,y,1,END),role='rim')
@lru_cache(1)
def paperbank():
 z=np.load(str(QA/'paper.npz'))
 return {int(k):z[k] for k in z.files}
def background(n,x,y):
 return boxlight(x,y)@U(paperbank()[n])
if __name__=='__main__':make()
