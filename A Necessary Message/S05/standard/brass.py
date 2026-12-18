"""Gold and ember states for the shaft. The wind cloth uses a separate hinge."""
from spear import *
PINS=np.loadtxt(R/'pins.csv',delimiter=',')
def cut(n,b):
 # The change from umber to brass is visible even within a single stroke.
 # Recover each exposure in the same vertical rod space.
 h,w=1096,96
 img=strip(n,b).astype('float32')
 M=place(n)
 y,x=np.indices((h,w),dtype='float32')
 screen=M[1,0]*x+M[1,1]*y+M[1,2]
 dy=PINS[hold(n)-1823,5]
 collar=337.+dy
 if n<1848:collar+=11.*unit((1848-n)/13)
 width=unit((59.2-x)/2.9)*unit((x-27.)/6.)
 bead=unit((collar+5.-y)/5.2)
 m=unit((screen+.25))*unit(815.63-screen)*np.maximum(width,bead)
 # Exclude the crimson fabric behind the hook.
 red=(img[:,:,2]-img[:,:,1])*1.2-(img[:,:,1]-img[:,:,0])
 m*=1.-unit((x-55.)/2.1)*unit((y-collar+4.)/7.)*unit((red-15.)/18.)
 glow=np.max(img-8.,axis=2)
 alpha=m*unit((glow-1.4)/9.)
 rgb=8.+(img-8.)/np.maximum(.18,unit((glow-1.4)/9.))[:,:,None]
 rgba=np.dstack([u8(rgb),u8(alpha*255.)])
 rgba[rgba[:,:,3]==0]=0
 return rgba,M
def shaft():
 st=Stack(SPEAR,1823,B,0,(1920,1080))
 drawings=[]
 for n,b in active(range(1823,B+1)):
  if hold(n)!=n:continue
  tex,M=cut(n,b)
  x,theta=readpole(n)
  first=n;last=n+int(hold(n+1)==n)
  st.still('Spear'+str(n),tex,64,first,last,float(M[0,2]),float(M[1,2]+132.),angle=np.rad2deg(theta))
  if n in (1829,1841,1854,1861,1864,1880,1890,1897):drawings.append(tex[:,:,:3])
 st.dump('spear.json')
 save(R/'Brass.jpg',np.hstack(drawings))
 print('pole exposures',len(st.layers))
if __name__=='__main__':shaft()
