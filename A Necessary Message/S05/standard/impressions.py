"""Estimate letterpress density against the restored image, by glyph."""
from light import *
def crops():return (np.s_[400:634,0:494],np.s_[397:654,829:1844])
def pressure(ground,reference,black=(32.,26.,24.)):
 top=ground.astype('float32')-np.float32(black)
 d=ground.astype('float32')-reference
 norm=np.sum(top*top,axis=2)
 alpha=np.sum(d*top,axis=2)/np.maximum(norm,90.)
 return unit(alpha)*unit((norm-68)/443.)
def impressions():
 sc=Scene([D/'illumination.json'],origin=0,h=1080,bg=8)
 ids=[1716,1725]+list(range(1726,1741))+list(range(1744,1765))+[1770,1778,1782,1789,1794,1799,1805]
 lines=[];stats=[]
 for n,b in grab(ids,False):
  a=sc.render(n)
  diff=c.absdiff(a,b)
  stats.append([n,diff[149:375].mean(),diff[165:740,510:820].mean(),diff[:128].mean()])
  m=pressure(a[389:642],b[389:642])
  v=c.GaussianBlur(m,(3,3),.65)
  if n not in (1726,1744) and not 1727<=n<=1762:continue
  dense=np.uint8(v>.61)
  hist=dense.sum(0)
  g=np.where(hist>31)[0]
  if not len(g):g=np.array([0])
  print(n,[(int(lo),int(hi)) for lo,hi in zip(g[np.r_[True,np.diff(g)>25]],g[np.r_[np.diff(g)>25,True]])],flush=True)
  area=m[:,:508] if n<=1740 else m[:,815:1831]
  tile=fit(u8(area*255),.35 if n<=1740 else .29)
  c.putText(tile,str(n),(4,17),0,.5,215,1,c.LINE_AA)
  lines.append(tile)
  if n in [1740,1762]:
   w=4 if n==1740 else 3
   while len(lines)%w:lines.append(np.zeros_like(tile))
   save(R/('print%d.jpg'%n),np.vstack([np.hstack(lines[k:k+w]) for k in range(0,len(lines),w)]))
   lines=[]
 np.savetxt(R/'material.csv',stats,fmt='%.5f',delimiter=',')
if __name__=='__main__':impressions()
