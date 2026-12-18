"""Fit perspective tilt, focal length and a separate distance for each plane.
Each fit needs >20 independent features and is regularised towards the optical axis."""
from .ranges import *
px,py=960.,408.
@lru_cache(1)
def points():return np.load(S/'optic.npy')
@lru_cache(1)
def groups():
 a=points().astype('float64')
 i=identify(a[:,1],a[:,2])
 return {n:r for n in range(4904,END) if len(r:=np.column_stack((a,i))[a[:,0]==n])}
def planefit(v,f=None,initial=None):
 x,y,u,h=(v[:,1:5]-[px,py,px,py]).T
 if initial is None:initial=(0.,np.median(h-y),.98)
 w=unit((32.-v[:,5])/18.)
 def error(k):
  tx,ty,s=k[:3];fl=f or k[3]
  c0=math.sqrt(1+(ty/fl)**2)
  z=1.-(ty*s/(fl*fl))*y
  dx=(x*s*c0+tx)/z-u
  dy=(y*s+ty)/z-h
  return np.r_[w*dx,w*dy,tx*1.18]
 p=least_squares(error,initial if f else [*initial,2900.],loss='soft_l1',f_scale=.65,
    x_scale='jac',bounds=([-12.,-1130.,.7],[12.,222.,1.6]) if f else ([-12.,-1130.,.7,700],[12.,222.,1.6,15000]))
 return [len(x),*p.x,np.median(np.abs(p.fun))]
def calibrate():
 rows=[]
 for n,t in groups().items():
  line=whole(n)
  k=(t[:,7]<=4)&(np.abs(t[:,4]-t[:,2]-line[1])<16.)
  entry=[n]
  for j in range(3):
   valid=k&[t[:,7]==0,(t[:,7]>=1)&(t[:,7]<=4),k][j]
   a=t[valid]
   if len(a)<15:entry+=[len(a),0,0,1,0,99];continue
   entry+=planefit(a)
  rows.append(entry)
  if n%20==0:print(n,np.array(entry[1:]).reshape(-1,6).round(4),flush=True)
 np.savetxt(S/'focal.csv',np.array(rows),fmt='%.6f',delimiter=',')
if __name__=='__main__':calibrate()
