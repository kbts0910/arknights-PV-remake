"""Enforce a common ice plane, full support and toe pivots on the registration.
After touchdown the support point is constant in world coordinates. At push-off
the centre of pressure moves to the forefoot and the heel rises around it."""
from .fitting import *
from scipy.ndimage import gaussian_filter1d
import csv
def pix(a):
 q=project(a[None])[0]
 return [q[0],q[1],F/q[2]]
def xyz(p):return basepose(*p[:3])
def ease(n,a,b):
 v=unit((n-a)/(b-a))
 return v*v*(3-2*v)
def interp(n,*v):return float(np.interp(n,v[::2],v[1::2]))
def interpolatepose(n):
 source=lift(guess(n),n)
 if n<2402:return source
 raw=np.load(DIR/f'p{n}.npy')
 if n<2419:
  # Early measurements are less reliable on the two ink silhouettes.
  blend=interp(n,2402,.25,2408,.45,2411,.55,2416,.61,2419,1.)
  p=source*(1.-blend)+raw*blend
 else:p=raw
 return p
def boom(p,n):
 x,y,z=xyz(p)
 # Support point below the rear face of the heel, 4 mm into the snow.
 return np.array(((p[0]-CX)/scale_ice(p[1]-3),(F*C-(p[1]-CY)*S)/scale_ice(p[1]-3),-PLANE))
def poses():
 ns=[n for n in range(2394,2482) if n not in exposures()]
 raw=np.array([interpolatepose(n) for n in ns])
 q=raw.copy()
 for i,sigma in enumerate([.81,.71,1.03,.81,1.27,1.35,1.3,1.05]):
  q[:,:,i]=gaussian_filter1d(raw[:,:,i],sigma,axis=0,mode='nearest')
 # Offsets in the physical snow path at the three observed double supports.
 marks=[[1,2398,2414,2418],[0,2414,2437,2443],[1,2437,2463,2468],[0,2463,2481,2481]]
 loc=[np.array((0.,0.,-PLANE))]
 for j in range(1,len(marks)):
  side,n=marks[j][:2]
  pair=q[ns.index(n)]
  loc.append(loc[-1]+boom(pair[side],n)-boom(pair[1-side],n))
 # Stabilise the tracking camera. The two soles describe one camera position at
 # each double support. Forward translation must remain strictly monotone.
 cam=[]
 for i,n in enumerate(ns):
  for j,(side,on,off,_) in enumerate(marks):
   if n<=off:break
  cam.append(loc[j]-boom(q[i,side],n))
 cam=np.array(cam)
 cam[:,0]=gaussian_filter1d(cam[:,0],1.12,mode='nearest')
 cam[:,1]=gaussian_filter1d(cam[:,1],1.08,mode='nearest')
 if np.any(np.diff(cam[:,1])<0):raise ValueError('Camera reversed')
 # Each active interval is keyed separately. The ice-plane velocity does
 # not have to be estimated again to render the reflections and the boot prints.
 status=[['air','air'] for _ in ns]
 for j,(side,on,off,release) in enumerate(marks):
  # Forward edge of the sole remains fixed under the advancing boot.
  home=loc[j]
  twist=[-2.2,2.35,-1.8,2.1][j]
  ball=np.array([0.,124.,0.])
  pivot=home+rotZ(ball[None],twist)[0]
  for i,n in enumerate(ns):
   if n<on-5 or n>release+3:continue
   p=q[i,side]
   weight=ease(n,on-5,on)*(1-ease(n,release,release+3))
   bearing=rotZ(rotY(rotX(ball[None],p[3]),p[7]),p[4])[0]
   if n<=off:
    p[4]=p[4]*(1.-weight)+weight*twist
    p[3]=p[3]*(1.-weight)
    p[7]=p[7]*(1.-weight)
    place=home-cam[i]
    if n>=on:status[i][side]='plant'
   else:
    # Only roll over the front edge once the opposite heel has taken weight.
    # A brief delay is visible as a flat boot on the last contact drawing.
    if off in (2437,2463):
     u=ease(step(n),step(off),step(release)+1.)
     p[3]*=.36+.64*u
     p[7]*=.68+.32*u
     bearing=rotZ(rotY(rotX(ball[None],p[3]),p[7]),p[4])[0]
    place=pivot-bearing-cam[i]
    if n<=release:status[i][side]='pivot'
   rawlocation=xyz(p)
   point=rawlocation*(1.-weight)+place*weight
   if weight>0:p[:3]=pix(point)
 # Resolve the actual low point of the sole, without burying the heel in a swing.
 for i,n in enumerate(ns):
  for side in (0,1):
   p=q[i,side];m=model(bool(side))
   point=xyz(p)
   bot=deform(m,p)[:,2].min()
   if status[i][side]=='air':
    altitude=max(0.,float(bot+PLANE))
    if n<=2410 and side==0:altitude=min(altitude,155.)
    # Preserve the position in the image while correcting the clearance.
    # Open up a narrow sliver of sky between the snow and the upturned toe.
    gap=0.
    if side==1:
     gap=interp(n,2418,0.,2419,1.,2421,4.,2422,7.,2424,26.,2425,31.,
                2426,23.,2427,15.,2429,8.,2432,2.,2435,0.,2468,0.,
                2469,1.,2470,5.,2471,9.,2473,23.,2474,26.,2475,20.,2477,12.,2481,4.)
    elif n>2443:
     gap=interp(n,2443,0.,2444,3.,2445,6.,2446,9.,2448,27.,2453,28.,2457,6.,2462,0.)
    if gap>altitude:
     # Adjust the depth as well as the height for a non-skating swing.
     delta=gap-altitude
     scale=(1.-delta*.87/max(261.,-point[2]))
     point[:2]*=scale
     altitude=gap
   elif status[i][side]=='pivot':altitude=-3.
   else:altitude=-3.25
   point[2]+=(-PLANE+altitude)-bot
   p[:3]=pix(point)
 # Hand-timed bottom contours on the three heel-to-toe rolls. Reconcile
 # lens depth, preserving the world-space clearance of the leading edge.
 arcs=[(1,2419,[789,744,697,650,590,496,457,465,466,447,414]),
       (0,2444,[701,665,617,565,467,425,392,386,378]),
       (1,2469,[746,709,661,606,511,467,463,464,462,445,428,409,391])]
 for side,n0,trace in arcs:
  shifts=[]
  for n,h in enumerate(trace,n0):
   i=ns.index(n)
   p=q[i,side];m=model(bool(side),True)
   v=deform(m,p)
   a=project(v)
   # Forward travel of the toe is slower at the beginning of its roll.
   j=np.argmax(a[:,1]);d=a[j,2]
   delta=(a[j,1]-h)*d/(C*(h-CY)+F*S)
   shifts.append(float(np.clip(delta*.87,-118.,70.)))
  shifts=gaussian_filter1d(np.r_[0.,shifts,0.],.72)[1:-1]
  for n,dy in enumerate(shifts,n0):
   p=q[ns.index(n),side]
   a=xyz(p);r=(C*a[1]-S*a[2])
   a[1]+=dy
   a[0]*=1.+C*dy/r
   p[:3]=pix(a)
 from .toe import align
 cam=align(q,cam,ns,status,loc,PLANE)
 # Retain exact frame doubles.
 return {str(n):dict(p=q[ns.index(n if n in ns else n-1)].tolist(),
                     cam=cam[ns.index(n if n in ns else n-1)].tolist(),
                     mode=status[ns.index(n if n in ns else n-1)])
                     for n in range(2394,2482)},np.array(loc)
@functools.lru_cache(1)
def rig():return json.loads((D/'steps.json').read_text())
def feet(n):return np.array(rig()['frames'][str(n)]['p'])
def camera(n):return np.array(rig()['frames'][str(n)]['cam'])
def mode(n):return rig()['frames'][str(n)]['mode']
def build():
 data,marks=poses()
 (D/'steps.json').write_text(json.dumps(dict(frames=data,marks=marks.tolist(),floor=-PLANE),indent=1))
 table=[]
 for n in range(2394,2482):
  p=feet(n);cam=camera(n)
  for side in (0,1):
   a=p[side];code=mode(n)[side]
   xyz0=xyz(a)+cam
   bottom=np.min(deform(model(bool(side)),a)[:,2])+PLANE
   table.append([n,side,code,*xyz0,bottom,*cam[:2],*a])
 with (Q/'world.csv').open('w',newline='') as f:
  u=csv.writer(f);u.writerow('n side role X Y Z clearance cameraX cameraY x y scale roll yaw bend sway bank'.split());u.writerows(table)
 print(np.round(marks).astype(int),flush=True)
 for side in [0,1]:
  for left,right in ([ (2414,2437),(2463,2481) ] if side==0 else [ (2398,2414),(2437,2463) ]):
   patch=np.array([r[3:6] for r in table if r[1]==side and r[2]=='plant' and left<=r[0]<=right])
   if len(patch)>1:print('Foot',side,left,right,'drift mm',np.ptp(patch,axis=0),flush=True)
 if 'test' in sys.argv:
  for frames in [[2404,2409,2412,2414,2416,2418,2420,2422,2424,2427,2432,2436],[2437,2440,2443,2445,2449,2453,2459,2463,2465,2467,2470,2474]]:
   diagnostic(frames,feet,'ground')
if __name__=='__main__':build()
