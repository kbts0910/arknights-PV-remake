"""Character landmark probes, retaining the spaces between individual locks."""
from survey import *
def spans(row,k=3):
 x=np.where(row)[0]
 if len(x)<2:return []
 return [(int(l),int(r)) for l,r in zip(x[np.r_[True,np.diff(x)>2]],x[np.r_[np.diff(x)>2,True]]) if r-l>=k]
def inspect():
 chosen=[2482,2488,2497,2507,2514,2522,2529,2536,2544,2550,2555,2561,2566,2570,2572,2574,2576,2578,2580,2582,2584,2586,2589,2591,2594,2596,2598]
 out=[]
 for n,im in active(range(NEAR,FAR)):
  g=im[:,:,1]
  m=g<166;m[:,:402]=0;m[:,1502:]=0
  # Use the densest blue-black span around the nape to estimate head movement.
  ps=[]
  for i in [256,303,347,378,403,422,448,469,485,510,527,557,586,624,660,710,761,804]:
   row=spans(m[i],3)
   longest=max(row,key=lambda p:p[1]-p[0]) if row else (-1,-1)
   ps.extend([*longest,(row[0][0] if row else -1),(row[-1][1] if row else -1)])
  out.append([n,*ps])
  if n in chosen:
   print(n,' '.join('%d=%d:%d/%d:%d'%(i,*ps[4*j:4*j+4]) for j,i in enumerate([256,303,347,378,403,422,448,469,485,510,527,557,586,624,660,710,761,804]) if j in (2,4,6,8,10,11,13,17)),flush=True)
 np.savetxt(R/'anchor.csv',out,delimiter=',',fmt='%d')
def grids():
 ids=[2482,2496,2512,2530,2547,2566,2572,2575,2577,2579,2581,2583,2585,2587,2591,2594]
 rows=[]
 for n,b in active(ids):
  m=b[:,384:1536].copy()
  for y in range(0,816,50):
   c.line(m,(0,y),(1151,y),(124,104,74),1)
   for x in [24,462,920]:
    c.putText(m,str(y),(x,y+18),0,.56,(60,70,181),1,c.LINE_AA)
  for x in range(400,1536,50):
   c.line(m,(x-384,0),(x-384,815),(82,144,158),1)
   for y in [30,225,475,761]:
    if not x%100:c.putText(m,str(x),(x-381,y),0,.55,(14,164,44),1,c.LINE_AA)
  tile=fit(m,.58)
  c.putText(tile,str(n),(12,114),0,.68,(12,38,216),2,c.LINE_AA)
  rows.append(tile)
  if len(rows)==4:
   save(R/('Grid%d.jpg'%ids.index(n)),np.vstack([np.hstack(rows[:2]),np.hstack(rows[2:])]))
   rows=[]
if __name__=='__main__':
 inspect()
 grids()
