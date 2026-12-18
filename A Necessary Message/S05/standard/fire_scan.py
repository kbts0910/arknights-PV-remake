"""Measure the spear, independent fire colour and travelling brush pressure."""
from motion import *
from exposure import hold
A,B=1821,1897
def active(ids):
 for n,m in grab(ids,False):yield n,m[132:948].copy()
def guess(n):
 keys=[1823,1830,1837,1845,1853,1862,1873,1884,1893,1897]
 x=np.interp(n,keys,[209,200,184,162,126,117,113,100,80,78])
 slope=np.interp(n,keys,[.51,.52,.54,.57,.607,.62,.63,.65,.672,.679])
 return x,slope
def mast(n,b):
 x0,slope=guess(n)
 ys=np.arange(120,779,3)
 x=np.arange(607)
 xx=np.tile(x,(len(ys),1))
 ref=(x0+(ys[:,None]-250)*slope)
 width=np.abs(xx-ref)
 # The shaft is the warm highlight immediately to the left of the cloth.
 E=b[ys,:607].astype('float32')
 gray=(E[:,:,0]*.38+E[:,:,1]*.49+E[:,:,2]*.13)-8.
 gray=c.GaussianBlur(gray,(5,1),1.1)
 gray[width>89]=0
 best=gray.argmax(1)
 ok=gray.max(1)>max(3.,.19*gray.max())
 if ok.sum()<10:return [x0,slope,0,0,0]
 pts=np.column_stack([best[ok],ys[ok]]).astype('float32')
 vx,vy,x,y=map(float,c.fitLine(pts,c.DIST_WELSCH,0,.01,.01).ravel())
 if abs(vy)<.1:return [x0,slope,0,0,0]
 a=vx/vy
 intercept=x+a*(250-y)
 q=ok&(np.abs(best-((ys-250)*a+intercept))<5)
 if q.sum()<13:return [intercept,a,0,0,0]
 a,b=np.polyfit(ys[q]-250,best[q],1)
 return [b,a,q.sum(),float(np.median(gray.max(1)[q])),np.std(best[q]-a*(ys[q]-250)-b)]
def scan():
 table=[]
 for n,a in active(range(A,B+1)):
  pole=mast(n,a)
  # Keep a region above the fabric for the ring colour fit.
  checks=[a[8:76,892:1022],a[45:178,1139:1329],a[630:803,775:1198],a[208:530,590:726],a[176:387,1246:1367]]
  palette=[]
  for b in checks:
   upper=b[:,:,0]
   sel=b[upper>=np.percentile(upper,92)]
   palette+=np.median(sel,axis=0).astype(int).tolist()
  table.append([n,*pole,*palette])
 np.savetxt(R/'fire.csv',table,delimiter=',',fmt='%.5f')
if __name__=='__main__':scan()
