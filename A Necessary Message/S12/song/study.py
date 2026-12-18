from contact import *
def study():
 ids=[4427,4438,4450,4467,4470,4492,4502,4503,4516]
 rois=[(1408,95,1790,269),(2120,1170,2388,1530),(1250,1200,1580,1440),(786,775,1024,928)]
 for j,rect in enumerate(rois):
  rows=[]
  for n in ids:
   m=chain(local('C',n),move(*rect[:2]))
   def f(name):
    v=load(name+str(n)+'.png')
    return warp(v,m,wh(rect),True,cv.INTER_CUBIC)
   v=f('check');p=f('exposed')
   nz=(p.max(2)>0)&(v.max(2)>0)
   if np.mean(nz)<.03:continue
   d=cv.absdiff(v,p)
   print(n,j,np.round(d[nz].mean(),3))
   tile=np.hstack([v,p,u8(2.*U(d))])
   cv.putText(tile,str(n),(4,23),0,.56,(83,138,214),1,cv.LINE_AA)
   rows.append(tile)
   if len(rows)==3:dump('view%d_%d'%(j,n),np.vstack(rows));rows=[]
if __name__=='__main__':study()
