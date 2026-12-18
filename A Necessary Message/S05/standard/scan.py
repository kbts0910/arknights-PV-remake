"""Identify exposure holds, blackout and independent letter and fire beats."""
from motion import *
def scan():
 frames=[]
 prev=None
 rows=[]
 for n,b in grab(range(1714,1901),False):
  if 1716<=n<=1774:
   if n in range(1728,1741) or n in range(1744,1759) or n%3==0:
    left=b[384:660,82:460]
    right=b[384:660,922:1370]
    tile=fit(np.hstack([left,right]),.34)
    c.putText(tile,str(n),(4,17),c.FONT_HERSHEY_SIMPLEX,.6,(25,11,238),1,c.LINE_AA)
    frames.append(tile)
  if 1817<=n<=1899 and (n%2==0 or n in [1821,1823,1825,1827,1829,1831,1855,1857,1859,1861,1863,1865,1867,1895,1897]):
   tile=fit(b[132:948],.22)
   c.putText(tile,str(n),(4,20),c.FONT_HERSHEY_SIMPLEX,.55,(151,153,217),1,c.LINE_AA)
   rows.append(tile)
  Y=b[:,:,1]
  d=c.absdiff(prev,Y) if prev is not None else Y*0
  pieces=[np.s_[:132],np.s_[132:948],np.s_[948:],np.s_[:132,539:1301],np.s_[430:570,510:949],np.s_[160:810,19:433],np.s_[310:830,1390:1912]]
  cur=[n,d.mean(),*[d[r].mean() for r in pieces],*[Y[r].mean() for r in pieces],*Y[80:132:10].mean(1)]
  if n==1714:stats=[]
  stats.append(cur)
  prev=Y.copy()
 np.savetxt(R/'beats.csv',stats,delimiter=',',fmt='%.4f')
 for name,tiles,k in [('glyphs',frames,4),('fire',rows,3)]:
  tiles+= [np.zeros_like(tiles[0])]*((-len(tiles))%(k*8))
  for j in range(0,len(tiles),8*k):
   sheet=np.vstack([np.hstack(tiles[i:i+k]) for i in range(j,j+k*8,k)])
   save(R/('%s%d.jpg'%(name,j//(8*k))),sheet)
if __name__=='__main__':scan()
