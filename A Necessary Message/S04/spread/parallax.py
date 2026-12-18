"""Inspect life of the moving daubs on a separate pane in front of the three panels."""
from .lens import *
def identify(n):
 box=(0,132,1920,816)
 scene,ref=field(n,box)
 y=value(ref);v=value(scene)
 delta=y-v
 bright=unit((delta-17.)/46.)*unit((y-94.)/65.)
 black=unit((-delta-15.)/34.)*unit((123.-y)/78.)
 red=unit((ref[:,:,2].astype('float32')-scene[:,:,2]-27.)/56.)*unit((ref[:,:,2].astype('float32')-ref[:,:,0]-9.)/35.)
 marks=np.maximum(bright,black*.7)
 marks[:6]=0;marks[-6:]=0
 if n<1644:marks[:642,:408]=0
 if n<1585:
  marks[340:485,1232:1748]=0;marks[365:425,392:515]=0
 if n>=1585 and n<1644:marks[:,987:1712]=0
 if n>=1644:marks[301:455,1222:1652]=0
 if n>=1681:
  marks[278:525,:625]=0;marks[278:525,787:]=0
 count,labels,stats,centres=c.connectedComponentsWithStats((marks>.37).astype('uint8'),8)
 out=[]
 for i in np.where(stats[:,4]>=22)[0]:
  x,y,w,h,area=stats[i]
  if not i or min(w,h)<4 or w*h>40000 or area/(w*h)<.073:continue
  sl=np.s_[y:y+h,x:x+w]
  mask=labels[sl]==i
  col=ref[sl][mask]
  colour=np.median(col,axis=0)
  strength=delta[sl][mask]
  if np.percentile(abs(strength),90)<53:continue
  cx,cy=centres[i]
  out.append([n,round(cx,1),round(cy+132,1),w,h,area,int(np.median(strength)),*colour.astype(int)])
 return sorted(out,key=lambda k:-k[5])
def run():
 out=[]
 for n in range(1477,1703):
  data=identify(n);out+=data
  if n%11==0 or n in [1477,1529,1530,1583,1584,1585]:
   print(n,len(data),' '.join('%i,%i/%i/%i'%(x,y,a,d) for t,x,y,w,h,a,d,*c in data[:9]),flush=True)
 np.savetxt(R/'parallax.csv',out,delimiter=',',fmt='%i,%.1f,%.1f,%i,%i,%i,%i,%i,%i,%i')
if __name__=='__main__':run()
