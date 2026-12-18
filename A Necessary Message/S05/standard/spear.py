"""The recurved pole is held as a vertical drawing in its own coordinates."""
from fire_scan import *
from Studio.layers import Stack
SPEAR=D/'spear'
POLES=np.loadtxt(R/'fire.csv',delimiter=',')
def readpole(n):
 x,a=POLES[hold(n)-A,1:3]
 return x,np.arctan(a)
def place(n,ox=0,oy=0,scale=1.):
 x,theta=readpole(n)
 M=c.getRotationMatrix2D((0.,0.),np.rad2deg(theta),scale)
 M[:,2]=[x,250]-M[:,:2]@np.array([48.-ox,350.-oy])
 return M
def strip(n,b,ox=0,oy=0,s=1.):
 return c.warpAffine(b,place(n,ox,oy,s),(96,1096),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP,borderValue=(8,8,8))
def calibrate():
 cols={}
 for n,b in active(range(1823,1898)):
  cols[n]=strip(n,b)
 def find(n,ref):
  im=cols[n][:400,:,1]
  template=cols[ref][206:309,30:68,1]
  scores=c.matchTemplate(im,template,c.TM_CCOEFF_NORMED)
  y,x=np.unravel_index(np.argmax(scores),scores.shape)
  def frac(v):
   a,b,c=v
   return (a-c)*.5/(a+c-2*b) if abs(a+c-2*b)>.001 else 0.
  dx=frac(scores[y,x-1:x+2]) if x>0 and x+1<scores.shape[1] else 0.
  dy=frac(scores[y-1:y+2,x]) if y>0 and y+1<scores.shape[0] else 0.
  return [x+dx-30,y+dy-206,scores[y,x]]
 results=[]
 for n,b in cols.items():
  results.append([n,*find(n,1848),*find(n,1868),*find(n,1858)])
 np.savetxt(R/'pins.csv',results,delimiter=',',fmt='%.4f')
if __name__=='__main__':calibrate()
