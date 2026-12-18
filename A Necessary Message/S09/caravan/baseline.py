"""Relative orientation of closeups, the turn and the later establishing shot."""
from painter import *
import csv
REF=3630
CLOSE=[3400,3417,3435,3436,3452,3477,3484,3490,3496,3500,3508,3513,3517,3524,3531,3538,3544,3548,REF]
def mask(n):
    a=np.ones((816,1920),np.uint8)*255
    if n<3436:
        a[180:,:][...,862:1597]=0
    if 3436<=n<=3548:
        a[:,:304]=0
        a[:,-304:]=0
        if 3450<=n<=3475:a[220:518]=0
    if n==REF:
        a[375:529,1459:]=0
    return a
def features(n,f):
    s=c.SIFT_create(nfeatures=4820,contrastThreshold=.012,edgeThreshold=15)
    grey=c.cvtColor(f[132:948],c.COLOR_BGR2GRAY)
    kp,des=s.detectAndCompute(grey,mask(n))
    return P([k.pt for k in kp]),des
def estimate(a,b,loose=.82):
    p,f=a
    q,g=b
    matches=c.BFMatcher().knnMatch(f,g,k=2)
    ids=[(r.queryIdx,r.trainIdx) for r,s in matches if r.distance<s.distance*loose]
    if len(ids)<6:return None
    u,v=np.int32(ids).T
    p,q=p[u],q[v]
    M,good=c.estimateAffinePartial2D(p.copy(),q.copy(),method=c.RANSAC,ransacReprojThreshold=2.45,maxIters=2500)
    if M is None:return None
    flags=good[:,0]>0
    M=np.vstack((M,[0.,0.,1.]))
    e=np.linalg.norm(points(M,p[flags])-q[flags],axis=1)
    return M,len(e),np.median(e)
def report():
    ref=frames([REF])[REF]
    fixed=features(REF,ref)
    desc={REF:fixed}
    rows=[]
    for n,img in grab(CLOSE[:-1],crop=False):
        d=features(n,img)
        base=estimate(fixed,d)
        desc[n]=d
        if base is None:
            print('failed',n,flush=True)
            continue
        M,count,err=base
        row=[REF,n,count,err,M[0,0],M[0,1],M[0,2],M[1,2]]
        rows.append(row)
        print(n,count,round(float(err),3),np.round(row[4:],4).tolist(),flush=True)
    for i,j in [(3435,3508),(3435,3513),(3417,3517),(3435,3496),(3435,3484),(3484,3531),
            (3484,3508),(3484,3548),(3531,3548),(3496,3500),(3508,3517),(3436,3484),
            (3436,3452),(3477,3484),(3400,3417),(3417,3435)]:
        base=estimate(desc[i],desc[j])
        if base is None:continue
        M,count,err=base
        row=[i,j,count,err,M[0,0],M[0,1],M[0,2],M[1,2]]
        rows.append(row)
        print(i,j,count,round(float(err),3),np.round(row[4:],4).tolist(),flush=True)
    np.savetxt(TRACK/'baseline.csv',rows,fmt='%.7f',delimiter=',')
if __name__=='__main__':report()
