from .guide import *
sys.path.insert(0,str(D))
import composite as p
def check():
 v=c.VideoCapture(str(D/'v8/Snowfield_01.mp4'));v.set(1,56)
 rows=[]
 ns=[224,227,229,231,234,237,246,254,265,274,277,290,296,307,318,321,324,331,334,343,346,349,352,361]
 for n,q in grab(ns):
  v.set(1,n)
  a=v.read()[1][256:816];b=p.roll(n)
  print(n,np.round([c.absdiff(q,s).mean() for s in (a,b)]+[c.absdiff(q[:,i:j],s[:,i:j]).mean() for i,j in [(0,1235),(1235,1920)] for s in [a,b]],2),flush=True)
  row=fit(np.hstack([q,a,b]),.246);c.putText(row,str(n),(5,23),0,.58,(37,38,184),1,c.LINE_AA)
  rows.append(row)
  if len(rows)==6:
   save(E/f'walls_{n}.jpg',np.vstack(rows));rows=[]
 v.release()
if __name__=='__main__':check()
