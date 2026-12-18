from .guide import *
sys.path.insert(0,str(D))
import composite as p
def check():
 v=c.VideoCapture(str(D/'v8/Snowfield_01.mp4'));v.set(1,56)
 rows=[]
 ns=[63,75,81,87,96,106,121,136,141,152,178,191,199,212,218,222,224,227,229,231,235,246,254,277,299,316,332,343,349,351]
 for n,q in grab(ns):
  v.set(1,n)
  a=v.read()[1][256:816];b=p.roll(n)
  print(n,np.round([c.absdiff(q,s).mean() for s in (a,b)]+[c.absdiff(q[:,i:j],s[:,i:j]).mean() for i,j in [(0,1235),(1235,1920)] for s in [a,b]],2),flush=True)
  row=fit(np.hstack([q,a,b]),.246);c.putText(row,str(n),(5,23),0,.58,(37,38,184),1,c.LINE_AA)
  rows.append(row)
  if len(rows)==6:
   save(E/f'checks_{n}.jpg',np.vstack(rows));rows=[]
 v.release()
if __name__=='__main__':check()
