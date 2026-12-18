"""Measure type separately from the black surround and painted hands."""
from lens import *
TOP=351;BOT=737
WHITE_BAND=(457,570)
def red_proxy(a):
 b,g,r=[U(q) for q in cv.split(a)]
 d=r-.56*g-.44*b
 value=.34*r+.46*g+.2*b
 neutral=fade(d,8.,51.)
 tone=.41*clip((d-2.)/154.)+.59*clip((value-12.)/112.)
 return u8(255.*tone*neutral*fade(g,193.,105.))
def white_proxy(a):
 b,g,r=[U(q) for q in cv.split(a)]
 w=np.minimum(b,g)
 return u8(255.*fade(w,72.,220.)*fade(abs(g-r),133.,40.))
def measure():
 glyphs=[];fine=[];spill=[]
 for n,v in grab(SPAN):
  y=red_proxy(v[TOP:BOT]);g=white_proxy(v[WHITE_BAND[0]:WHITE_BAND[1]])
  glyphs.append(y);fine.append(g)
  upper=area(v[:132],(64,11));lower=area(v[948:],(64,11))
  spill.append(np.vstack([upper,lower]))
  if n%25==0:print('mask',n,flush=True)
 glyphs=np.asarray(glyphs);fine=np.asarray(fine)
 np.savez_compressed(str(QA/'evidence.npz'),red=glyphs,white=fine,borders=np.asarray(spill))
 diag=np.mean(glyphs,axis=1)
 dump('motion_columns',up(diag.astype('uint8'),(1460,892)))
 q=np.mean(glyphs,axis=2)
 dump('motion_rows',up(q.astype('uint8'),(749,742)))
 a=np.mean(fine[:,:,:675],axis=1)
 b=np.mean(fine[:,:,-675:],axis=1)
 dump('small_columns',up(u8(np.hstack([a,b])*4.),(1350,740)))
 for n in [3286,3299,3304,3319,3333,3356,3365,3383,3396]:
  idx=n-START
  dump('type_'+str(n),glyphs[idx])
  dump('meta_'+str(n),fine[idx])
@lru_cache(1)
def masks():
 z=np.load(str(QA/'evidence.npz'))
 return z['red'],z['white'],z['borders']
def red(n):return masks()[0][n-START]
def white(n):return masks()[1][n-START]
def border(n):return masks()[2][n-START]
def groups(q,threshold=5.5,gap=4,minimum=4):
 spans=[];x=np.where(q>threshold)[0]
 for z in np.split(x,np.where(np.diff(x)>gap)[0]+1):
  if len(z)<minimum:continue
  spans.append((int(z[0]),int(z[-1]+1)))
 return spans
def report(ns):
 for n in ns:
  a=red(n).copy()
  if 3326<=n<=3357:a[:,803:1358]=0
  if n>=3358:a[:,:][...,783:1083]=0
  col=np.mean(a,axis=0);row=np.mean(a,axis=1)
  spans=groups(col,4.4,8)
  vertical=groups(row,1.08,4)
  print(n,' '.join('%d-%d'%v for v in spans),':',' '.join('%d-%d'%(t+TOP,b+TOP) for t,b in vertical))
if __name__=='__main__':measure()
