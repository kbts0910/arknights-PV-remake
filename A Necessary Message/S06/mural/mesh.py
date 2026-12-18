"""A 20-pixel flow lattice for the diagonal curl of the printed ink."""
from select_art import *
GRID=(96,54)
PV=(960,540)
def image_mesh(k,n):
 return chain(sr(.5,-.25,-.25),local(n),move(*origin(k)),sr(2.,.5,.5))
def pressure(guide,shot_image,ok,r=6):
 # A nearly scalar source displacement is visible as equal x/y feature residuals.
 # Track it from the drawing independently of the letter planes.
 def filtered(v):
  b=v.astype(U)
  return .57*b+.43*(b-blur(b,4.6))
 p=filtered(guide)
 q=filtered(shot_image)
 ink=clip(.11+.89*abs(q-blur(q,1.8))/28.)
 weight=ink*ok
 confidence=area(cv.blur(weight,(17,17)),GRID)
 q0=cv.copyMakeBorder(p,r,r,r,r,cv.BORDER_REFLECT)
 probes=[]
 for j in range(2*r+1):
  d=q0[j:j+PV[1],j:j+PV[0]]-q
  cost=weight*np.minimum(41.,abs(d))
  probes.append(area(cv.blur(cost,(17,17)),GRID))
 z=np.asarray(probes)
 loss=z/np.maximum(.021,confidence[None])
 prior=np.arange(-r,r+1,dtype=U)
 loss+=.094*abs(prior[:,None,None])**1.52
 pick=np.argmin(loss,axis=0)
 y,x=np.indices(pick.shape)
 raw=loss[pick,y,x]
 lower=loss[np.maximum(0,pick-1),y,x]
 upper=loss[np.minimum(2*r,pick+1),y,x]
 shift=.5*(lower-upper)/np.maximum(.005,lower+upper-2*raw)
 offset=2.*(pick.astype(U)+np.clip(shift,-.5,.5)-r)
 evidence=fade(confidence,.026,.189)*fade(raw,31.,10.)
 evidence*=.35+.65*fade(.5*(lower+upper)-raw,.28,3.9)
 a=blur(offset*evidence,.66)
 b=blur(evidence,.66)
 local=a/np.maximum(.12,b)
 spread=blur(a,1.54)/np.maximum(.12,blur(b,1.54))
 interp=fade(b,.035,.25)
 shift=local*interp+spread*(1.-interp)
 return np.clip(shift,-9.5,9.5).astype(U)
def field(k,n,plane,valid,v):
 mat=image_mesh(k,n)
 base=warp(plane,mat,PV)
 cnt=warp(valid,mat,PV)
 pic=area(v,PV)
 fresh=openmatte(n,pic)>0
 ok=fresh*fade(cnt.astype(U),.4,4.)
 orig=gray(pic)
 q=pressure(base,orig,ok,r=6 if k=='Hilt' else 4)
 if k=='Song':
  # The last view moves as one painting. The powder on the letters moves independently.
  q*=.15
 if n in [2258,2259] or n>=2405:q*=.18
 s=up(q,PV)*.5
 aligned=cv.remap(base,np.arange(960,dtype=U)+s,np.arange(540,dtype=U)[:,None]+s,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 a,b=[np.mean(abs(vv.astype(U)-orig)[ok>.73]) for vv in (base,aligned)]
 return q,[float(a),float(b),float(q.std())]
def acquire(k,start,end):
 plane=load(k+'_rough.png',0)
 valid=load(k+'_valid.png',0)
 measures=[];out=[];samples=[]
 for n,v in grab(range(start,end+1)):
  if n in HOLD and out:
   out.append(out[-1]);measures.append([n,*measures[-1][1:]]);continue
  q,line=field(k,n,plane,valid,v)
  out.append(q);measures.append([n,*line])
  if n%12==0 or n in (start,end):
   print(n,np.round(line,3),flush=True)
   samples.append(block(cv.applyColorMap(u8(q*14+128),cv.COLORMAP_TURBO),n,290))
 tag=k+str(start)
 np.savez(str(QA/('pressure_'+tag+'.npz')),frames=np.arange(start,end+1),scalar=np.asarray(out,dtype=U),metrics=np.asarray(measures))
 dump('pressure_'+tag,np.vstack(samples))
def merge():
 vals={};scores=[]
 for f in sorted(QA.glob('pressure_*.npz')):
  z=np.load(f)
  for n,u,m in zip(z['frames'],z['scalar'],z['metrics']):
   vals[int(n)]=u;scores.append(m)
 assert set(vals)==set(SPAN),sorted(set(SPAN)-set(vals))
 stack=[]
 for n in SPAN:
  if n in HOLD:stack.append(stack[-1]);continue
  k=shot(n)
  u=vals[n]
  q=.74*u;w=.74
  for j in [-1,1]:
   if n+j in SPAN and shot(n+j)==k:
    q+=.13*vals[n+j];w+=.13
  q=q/w
  if k=='Song':q*=0.
  stack.append(np.dstack([q,q]))
 np.savez_compressed(str(D/'mesh.npz'),uv=np.asarray(stack,dtype=U))
 np.savetxt(str(QA/'pressure.csv'),sorted(scores,key=lambda x:x[0]),delimiter=',',fmt='%.6f',header='n,before,after,std')
@lru_cache(1)
def fields():
 return np.load(str(D/'mesh.npz'))['uv']
def deformation(n):return fields()[n-START]
def rectify(n,img,size=SIZE):
 # For display, UV is the sampling offset in full-res pixels, positive into the drawing.
 if n>=2316:return img
 u=up(deformation(n),size)
 x=np.arange(size[0],dtype=U)+u[:,:,0]*(size[0]/1920.)
 y=np.arange(size[1],dtype=U)[:,None]+u[:,:,1]*(size[1]/1080.)
 return cv.remap(img,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def backmap(n,k,rect):
 # Restore the pre-displacement brushwork in a common reference space.
 l,t,r,b=rect;w=r-l;h=b-t
 m=project(n,(l,t),k)
 i,j=20,20
 # Interpolate a low-resolution inverse field, then fuse with camera sampling.
 low=(int(np.ceil(w/i)),int(np.ceil(h/j)))
 du=np.zeros((low[1],low[0],2),U)
 if n<2316:
  ax=(np.arange(low[0],dtype=U)+.5)*(w/low[0])-.5
  ay=(np.arange(low[1],dtype=U)+.5)*(h/low[1])-.5
  p=np.stack(np.meshgrid(ax,ay),axis=2)
  q=transform(p,m).astype(U)
  for _ in range(2):
   c=(q-du-9.5)/20.
   du=cv.remap(deformation(n),c,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 x=np.arange(w,dtype=U);y=np.arange(h,dtype=U)[:,None]
 data=up(du,(w,h))
 data[:,:,0]=(x*U(m[0,0])+y*U(m[0,1])+U(m[0,2]))-data[:,:,0]
 data[:,:,1]=(x*U(m[1,0])+y*U(m[1,1])+U(m[1,2]))-data[:,:,1]
 return data
if __name__=='__main__':
 k=sys.argv[1]
 if k=='merge':merge()
 else:
  a,b,_=SHOTS[k]
  if len(sys.argv)==4:a,b=int(sys.argv[2]),int(sys.argv[3])
  acquire(k,a,b)
