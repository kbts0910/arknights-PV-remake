from lens import *
def registration(one,two):
    q=c.SIFT_create(nfeatures=4500,contrastThreshold=.016)
    desc=lambda p:q.detectAndCompute(c.cvtColor(p,c.COLOR_BGR2GRAY),None)
    a,da=desc(one)
    b,db=desc(two)
    matches=c.BFMatcher().knnMatch(da,db,k=2)
    pts=[(a[u.queryIdx].pt,b[u.trainIdx].pt) for u,v in matches if u.distance<.78*v.distance]
    p=np.float32(pts)
    M,good=c.estimateAffinePartial2D(p[:,0].copy(),p[:,1].copy(),method=c.RANSAC,ransacReprojThreshold=1.3)
    g=good[:,0]>0
    M=np.vstack((M,[0.,0.,1.]))
    err=np.linalg.norm(points(M,p[g,0])-p[g,1],axis=1)
    return M,len(err),np.median(err)
if __name__=='__main__':
    shots={n:im[132:948] for n,im in grab([2900,3000,3062,3277],crop=False)}
    for i in [3062,3277,3000]:
        for j in ([2900,3000] if i!=3000 else [2900]):
            M,count,err=registration(shots[i],shots[j])
            print(i,j,M,count,err,flush=True)