"""Stage coordinates for two gestures. Cameras are measured independently of the words."""
from tack import *
from art import grid
A=(3285,3335,3319)
B=(3323,3399,3356)
ANCHOR=U([920.,525.])
def pivot(s,dx,dy,theta=0.):
 m=sr(s,0.,0.,theta)
 m[:,2]=ANCHOR+np.array([dx,dy])-m[:,:2]@ANCHOR
 return m
def shifts(m):return np.array([parts(m)[0],*(transform(ANCHOR,m)-ANCHOR),parts(m)[3]])
def accumulate(turns,anchor):
 out={anchor:sr(1.)}
 for n in range(anchor+1,max(turns)+1):out[n]=chain(turns[n],out[n-1])
 for n in range(anchor,min(turns)-1,-1):out[n-1]=chain(inv(turns[n]),out[n])
 return out
def rough_a():
 keys=U([[3286,1.024,43.,-74.,2.05],[3293,1.022,42.,-60.,1.88],
         [3298,1.012,31.,-47.,1.8],[3301,1.009,31.,-42.,1.65],
         [3304,1.005,24.,-37.,1.76],[3308,.997,14.2,-23.,1.66],
         [3312,.997,7.91,-12.9,1.52],[3315,.995,4.,-3.,1.21],
         [3319,.997,1.2,3.8,.76],[3322,.999,1.19,6.4,.36],
         [3325,1.,.89,6.4,.13],[3329,1.,.65,4.65,.07],[3335,1.,.5,3.3,.01]])
 turns={}
 for n in range(A[0]+1,A[1]+1):
  guess=np.array([np.interp(n,keys[:,0],t) for t in keys[:,1:].T])
  if n in HOLD:turns[n]=sr(1.);continue
  m,k=apply(n)
  delta=shifts(m)-guess
  confidence=fade(k,15.,55.)*fade(np.linalg.norm(delta[1:3]),19.,3.)
  guess+=np.clip(delta,[-.004,-3.,-4.,-.35],[.004,3.,4.,.35])*confidence*.79
  turns[n]=pivot(*guess)
 return accumulate(turns,A[2])
def rough_b():
 turns={}
 rows=[]
 for n in range(B[0]+1,B[1]+1):
  if n in HOLD:
   turns[n]=sr(1.);continue
  m,k=apply(n)
  s,x,y,r=shifts(m)
  if n<3334:x,y,s=-.037,-2.078,.99634
  x=float(np.clip(x,-.18,.11));y=float(np.clip(y,-2.27,-1.94))
  s=float(np.clip(s,.99595,.99721))
  turns[n]=pivot(s,x,y,0.)
  rows.append([n,k,s,x,y,r])
 out=accumulate(turns,B[2])
 return out
def show():
 first=rough_a();second=rough_b()
 dims=[(50,100,1300,1140),(230,85,1800,1010)]
 for idx,(mat,keys,tag) in enumerate([
   (first,[3285,3288,3292,3295,3298,3301,3304,3307,3312,3319,3325,3330],'reach'),
   (second,[3323,3325,3328,3330,3333,3343,3348,3356,3366,3377,3389,3399],'lift')]):
  tiles=[];l,t,r,b=dims[idx];scale=(r-l)/400.;h=round((b-t)/scale)
  for n,v in grab(keys):
   ink=red(n)
   v[TOP:BOT][ink>103]=0
   v[:132]=0;v[948:]=0
   q=warp(v,chain(mat[n],sr(scale,l,t)),(400,h),True)
   q=u8(255.*np.maximum(0.,(q.astype(U)-6.)/249.)**.51)
   tiles.append(block(q,n,400))
   print(n,np.round(shifts(mat[n]),3),flush=True)
  dump(tag+'_registration',np.vstack([np.hstack(tiles[j:j+3]) for j in range(0,12,3)]))
if __name__=='__main__':show()
