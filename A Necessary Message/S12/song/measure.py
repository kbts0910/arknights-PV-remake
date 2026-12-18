from contact import *
def inspect():
 rows=[]
 for n,v in grab([4380,4394,4410,4427,4438,4448,4467,4487,4495,4502,4517,4520]):
  j=0;rect=REGIONS[j]
  d=sample(n,v,j)
  x,y=rectmap(rect)
  u,v=gust(n)
  chosen=np.array([d[:,:,0]>164,d[:,:,1]>211,d[:,:,2]>225,np.abs(x-u-1767)<88]).all(0)
  _,inds,q,t=cv.connectedComponentsWithStats(np.uint8(chosen),8)
  marks=[]
  for j,s in enumerate(q):
   if j==0 or s[-1]<23 or s[-1]>1800:continue
   a,b=t[j]
   marks.append([int(a+rect[0]-u),int(b+rect[1]-v),int(s[2]),int(s[3])])
  print(n,marks)
  for name,(a,b),*extra in FLECKS:
   x0=a+u-rect[0];y0=b+v-rect[1]
   if not(0<=x0<d.shape[1] and 0<=y0<d.shape[0]):continue
   cv.circle(d,(round(x0),round(y0)),3,(10,97,253),1,cv.LINE_AA)
  cv.putText(d,str(n),(2,325),0,.5,(236,165,64),1)
  rows.append(d)
 dump('tracking',np.vstack([np.hstack(rows[j:j+4]) for j in [0,4,8]]))
if __name__=='__main__':inspect()
