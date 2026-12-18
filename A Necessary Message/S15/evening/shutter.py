"""Independent upper and lower gate blades. The top stops widening 9
exposures before the lower jaw. Edge antialias is adjusted in matte opacity,
so the image behind the aperture remains live."""
from dolly import *
SHADE=D/'shutter'
SHADE.mkdir(exist_ok=True)
@functools.lru_cache(1)
def register():return np.loadtxt(R/'aperture.csv',delimiter=',')
def gate(n):
 n=min(n,5580)
 q=register()[n-FIRST]
 u0,b0=map(int,q[1:3]);upper=q[7:23];lower=q[23:39]
 def edge(v0,p,sgn):
  level=float(np.median(p[8:14]))
  normalized=unit(p/max(1.,level))
  a=np.flatnonzero(normalized>.043)
  h=max(3,int(a[0])) if len(a) else 4
  pos=v0+sgn*(h-4)
  return pos,normalized[h:h+3]
 y,a=edge(u0,upper,1)
 b,c0=edge(b0-1,lower,-1)
 return y,b+1,a,c0
def build():
 st=stack(SHADE,SCENERY,LAST)
 rows=[]
 for n in range(SCENERY,LAST+1):
  y,b,a,v=gate(n)
  rows.append((n,y,b,*a,*v))
 stop=np.array(rows)
 np.savetxt(D/'gate.csv',stop,fmt='%.6f',delimiter=',',header='frame,top,bottom,topEdge0,topEdge1,topEdge2,lowEdge0,lowEdge1,lowEdge2')
 black=np.zeros((290,1920,3),'uint8')
 hair=np.zeros((1,1920,3),'uint8')
 for i,k in enumerate(['Top','Bottom']):
  st.track('Mask'+k,black,40.+i*.08,[[n,0.,t-290 if i==0 else b,1.,1.,0.] for n,t,b,*_ in rows])
  for j in range(3):
   st.track(k+'Rim'+str(j),hair,40.3+i*.08+j*.02,[[n,0.,t+j if not i else b-1-j,1.,1.-a[j+3*i],0.] for n,t,b,*a in rows])
 # Residual dark red embers between the last visible sky and the black card.
 p=np.zeros((816,1920,3),'uint8')
 st.still('Nightfall',p,30.,5619,LAST,0,132)
 v,u=np.indices((203,259),dtype='float32')
 w=np.exp(-.5*(((u-124.)/29.)**2+((v-93.)/21.)**2))
 dim=u8(w[:,:,None]*np.float32([0.,1.,3.]))
 st.still('Afterglow',dim,30.1,5619,LAST,994.0,278.,1.,4.)
 st.dump()
 print('Aperture',len(rows),'exposures')
 for n in [5377,5380,5422,5491,5503,5504,5512,5513,5526,5594]:print(n,gate(n))
if __name__=='__main__':build()
