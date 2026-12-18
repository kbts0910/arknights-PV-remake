"""Contact sheet corrections, entered as screen distances on the heel and
the shaft. Compensate in world space under the common perspective lens."""
from .view import *
def k(n,*a):return float(np.interp(n,a[::2],a[1::2]))
def dx(n,j):
 if not j:
  return k(n,2394,1,2404,3,2408,22,2410,16,2412,6,2415,6,2418,0,2423,-2,2428,2,2436,4,
     2437,13,2438,25,2439,37,2440,45,2441,42,2443,32,2444,18,2445,7,2446,3,2447,2,2448,-1,
     2452,-3,2456,0,2458,-4,2460,-10,2461,-10,2462,-7,2463,-5,2465,0,2468,6,2471,0,2475,-1,2481,-6)
 return k(n,2394,0,2405,3,2408,9,2411,8,2413,0,2415,0,2416,11,2418,32,2419,42,2420,19,2421,1,
   2423,-4,2425,1,2427,0,2429,-2,2432,4,2433,16,2434,29,2435,31,2436,27,2437,15,
   2439,6,2441,4,2444,8,2458,9,2462,5,2463,3,2464,-3,2465,-9,2467,-3,2468,18,
   2469,30,2470,14,2471,-1,2472,-4,2474,-1,2476,0,2479,1,2481,3)
def upper(n,j):
 if j:
  return k(n,2394,0,2408,4,2412,11,2414,12,2416,7,2418,30,2419,35,2420,19,2422,2,2426,-2,
    2430,2,2432,5,2433,16,2435,37,2436,32,2437,17,2438,10,2439,4,2441,0,2445,-1,2453,-4,
    2458,-1,2461,3,2463,13,2465,6,2467,11,2468,30,2469,41,2470,24,2471,4,2474,0,2479,1,2481,6)
 return k(n,2394,0,2403,1,2407,17,2409,15,2411,3,2413,7,2415,15,2418,9,2421,4,2426,5,
   2430,6,2434,8,2436,6,2437,13,2438,29,2439,44,2440,54,2441,46,2443,34,2444,10,2445,-5,2446,-4,
   2448,0,2455,1,2458,-6,2460,-15,2461,-14,2463,-4,2466,3,2469,6,2474,4,2478,3,2481,0)
def align(P,positions,ns,mode,loc,plane):
 old=P.copy()
 corrections=np.zeros_like(positions)
 delta=np.array([0.,-6.2,-20.2,-22.9])
 marks=[(1,2394,2414,2418,-2.2),(0,2414,2437,2443,2.35),(1,2437,2463,2468,-1.8),(0,2463,2481,2481,2.1)]
 for i,n in enumerate(ns):
  terms=[]
  for r,(j,on,off,last,turn) in enumerate(marks):
   if not on<=n<=off:continue
   terms.append(delta[r]-dx(n,j)/P[i,j,2])
  corrections[i,0]=np.mean(terms)
 from scipy.ndimage import gaussian_filter1d
 corrections[:,0]=gaussian_filter1d(corrections[:,0],1.13,mode='nearest')
 newcam=positions+corrections
 for r in range(len(marks)):loc[r][0]+=delta[r]
 shaft=[np.flatnonzero((m.P[:,2]>207)&(m.P[:,2]<263)&(abs(m.P[:,0])>19)) for m in (model(False),model(True))]
 for i,n in enumerate(ns):
  for j in (0,1):
   p=P[i,j];b=old[i,j];m=model(bool(j))
   x=b[0]+dx(n,j)
   if mode[i][j]=='plant':
    r=next(r for r,(s,on,off,last,_) in enumerate(marks) if j==s and on<=n<=off)
    p[0]+=p[2]*(delta[r]-corrections[i,0])
   elif mode[i][j]=='pivot':
    r=next(r for r,(s,on,off,last,_) in enumerate(marks) if j==s and off<n<=last)
    fixed=loc[r]-newcam[i]
    ball=np.array([[0.,124.,0.]])
    fixed+=rotZ(ball,marks[r][-1])[0]
    # Solve for yaw at the pivot, preserving the pressure centre.
    for iteration in range(4):
     bearing=rotZ(rotY(rotX(ball,p[3]),p[7]),p[4])[0]
     u=fixed-bearing
     u[2]=basepose(*b[:3])[2]
     a=project(u[None])[0]
     p[:3]=[a[0],a[1],F/a[2]]
     if iteration<3:
      p[4]=np.clip(p[4]+(p[0]-x)/(p[2]*max(1.,bearing[1]*math.pi/180.)),-10.8,13.2)
   else:
    p[0]=x
    # Toe orientation as it moves from the supporting edge to the swing.
    add=(k(n,2418,0,2419,-.6,2420,-.25,2421,-1.1,2423,-1.6,2426,0.,2467,0.,2469,-1.2,2471,-1.4,2474,0.)
       if j else k(n,2442,0.,2444,1.,2446,1.5,2448,-1.,2452,0.))
    p[4]+=add
   goal=pose(m,b)[shaft[j],0].mean()+upper(n,j)
   # Two Newton updates on the lateral inclination of the shin.
   for t in range(2):
    actual=pose(m,p)[shaft[j],0].mean()
    p[6]=np.clip(p[6]+.97*(goal-actual)/(p[2]*2.17),-13.,14.)
 return newcam
