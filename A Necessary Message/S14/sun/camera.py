"""F4968 is a level reference view. Reference Z=0 is the plain, the shoes
touching it at y=621. A tilt is measured as the y displacement of the horizon.
World units use an estimated 1.70 m height, crown to heel."""
from .bundle import *
F=2211.37884
C0=np.array([960.,408.])
TOE=622.5
HEIGHT=1.70
RANGE=HEIGHT*F/205.
LENS_Z=(TOE-408.)*RANGE/F
@lru_cache(1)
def initial():
 p=np.loadtxt(S/'bundle.csv',delimiter=',')
 t,d,h=p[:,1:4].T
 t[:10]=[-734.,-713.1,-689.,-664.,-641.,-617.7,-595.4,-577.,-558.,-538.]
 # Refine these first positions from the sole while no mountain points
 # have emerged. The transit is roughly 21 pixels per exposure.
 t[:10]=[-729.4,-704.7,-681.1,-658.4,-635.9,-612.4,-590.6,-568.7,-546.2,-522.1]
 d[:16]=np.interp(np.arange(16),[0,8,15],[-.142,-.122,-.1048])
 h[:14]=np.interp(np.arange(14),[0,5,10,13],[11.,8.3,6.7,6.2])
 d=gaussian_filter1d(d,2.67,mode='nearest')
 d-=d[REF-START]
 h=gaussian_filter1d(h,2.1,mode='nearest')
 h-=h[REF-START]
 # Preserve the exact holds near the end of the tilt. Slight subpixel
 # fluctuations are still visible in the contrast of the clouds.
 t[105:]=gaussian_filter1d(t[105:],1.6,mode='nearest')
 t-=t[REF-START]
 return np.column_stack([t,d,h])
def pose(n):return initial()[n-START]
def forward(n,x,y,k):
 a,b=screen(x-960.,y-408.,k,F,*pose(n))
 return a+960.,b+408.
def rays(n,x,y):
 t,d,h=pose(n)
 # Direction (x,1,-y) before the camera rotation. This is a linear
 # parametrisation of the ray by distance along Blender's forward axis.
 rat=1./(1.+(y-408.)*t/(F*F))
 return (x-960.)*math.sqrt(1.+(t/F)**2)*rat,(y-408.-t)*rat
def back(n,x,y,k):
 a,b=rays(n,x,y)
 t,d,h=pose(n)
 return a*(1.-k*d)+960.,b*(1.-k*d)-k*h+408.
def global_pose(n):
 t,d,h=pose(n)
 return ((0.,d*RANGE,LENS_Z+h*RANGE/F),(math.pi/2.+math.atan(t/F),0.,0.))
def plane(n,k):
 p,q,h=pose(n)
 den=1.-q*k
 axis=np.float64([[math.sqrt(1.+(p/F)**2),0.,0.],[0.,1.,p*den+h*k],[0.,-p/(F*F),den-p*h*k/(F*F)]])
 M=np.array([[1.,0.,960.],[0.,1.,408.],[0.,0.,1.]])
 B=M@axis@np.linalg.inv(M)
 return B/B[2,2]
if __name__=='__main__':
 rows=[]
 for n in range(START,END):
  a,b=global_pose(n)
  rows.append([n,*pose(n),*a,*b])
 np.savetxt(D/'camera.csv',rows,fmt='%.9f',delimiter=',',header='frame,tilt,drive,lift,X,Y,Z,rx,ry,rz')
