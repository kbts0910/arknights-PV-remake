"""F2016–2076. Solve the diagonal camera move above the chessboard.
The registration uses high-contrast points in the central and lower rows of
the mosaic and compares against sparse wide-baseline correspondences.
"""
from exposure import *
from survey import views
import csv
BOARD_KEYS=[2016,2018,2020,2024,2028,2032,2038,2044,2050,2056,2062,2068,2075]
SAMPLE=2050
def features(f,n):
    _,mask=views(f,n)
    mask=c.resize(mask,(1440,612),interpolation=c.INTER_NEAREST)
    img=c.resize(f[132:948],(1440,612),interpolation=c.INTER_AREA)
    p=c.cvtColor(img,c.COLOR_BGR2GRAY)
    clahe=c.createCLAHE(clipLimit=3.2,tileGridSize=(13,8))
    p=clahe.apply(p)
    gen=c.SIFT_create(nfeatures=1450,nOctaveLayers=3,contrastThreshold=.01)
    kp,desc=gen.detectAndCompute(p,mask)
    coords=np.float32([k.pt for k in kp])/.75
    desc/=np.maximum(.01,np.sum(desc,axis=1,keepdims=True))
    return coords,np.sqrt(desc)
def pairs(A,B,guide):
    if len(A[0])<5 or len(B[0])<5:return np.empty((0,4))
    index=c.BFMatcher(c.NORM_L2)
    matches=index.knnMatch(A[1],B[1],k=2)
    accepted=[(m.queryIdx,m.trainIdx) for m,k in matches if m.distance<.805*k.distance]
    if len(accepted)<5:return np.empty((0,4))
    i,j=np.asarray(accepted).T
    l,r=A[0][i],B[0][j]
    dist=np.linalg.norm(mapping(guide,l)-r,axis=1)
    return np.hstack((l[dist<79.],r[dist<79.]))
def weighted_fit(A,control,approach):
    # Tie unobserved corners loosely to the rail and use a robust,
    # iteratively reweighted fit for the observable knots of the plane.
    x=A[:,:2]
    y=A[:,2:]
    projected=mapping(control,x)
    U=(x-P([960.,408.]))/900.
    ones=np.ones(len(x))
    u,v=U.T
    basis=np.stack([ones,u,v,u*u,u*v,v*v],axis=1)
    errors=y-projected
    w=np.ones(len(x))
    weights=np.array([.006,.04,.04,.42,.33,.62])
    coef=np.zeros((6,2))
    for step in [12.,7.,4.,3.2,2.6,2.6]:
        req=basis.T*w[None,:]
        coef=np.linalg.solve(req@basis+np.diag(weights),req@errors)
        residual=np.linalg.norm(errors-basis@coef,axis=1)
        w=1./(1.+(residual/step)**2)
    return coef,np.percentile(residual,[25,50,75])
def transfer():
    features0={n:features(f,n) for n,f in grab(BOARD_KEYS,crop=False)}
    rows={}
    for j in range(len(BOARD_KEYS)):
        n=BOARD_KEYS[j]
        # Direct correspondence between the individual exposures avoids
        # the accumulated drift of successive registrations.
        origin=move(n,SAMPLE)
        if n==SAMPLE:
            rows[n]=np.zeros((6,2))
            continue
        matched=pairs(features0[n],features0[SAMPLE],origin)
        if len(matched)<20:
            print(n,len(matched),'fallback',flush=True)
            continue
        coef,r=weighted_fit(matched,origin,n)
        support=np.ptp(matched[:,:2],axis=0)
        print(n,len(matched),'support',np.rint(support).astype(int),'residual',r.round(2),flush=True)
        rows[n]=coef
    for n in BOARD_KEYS:
        if n not in rows:
            j=sorted(rows,key=lambda k:abs(k-n))[0]
            scale=min(1.44,max(.65,abs(n-SAMPLE)/max(1,abs(j-SAMPLE))))
            rows[n]=rows[j]*scale
    np.savez(CAM/'table.npz',**{str(n):v for n,v in rows.items()})
    for n in BOARD_KEYS:
        p=P([[0,0],[1920,0],[0,816],[1920,816],[960,408]])
        coords=global_points(n,p)
        print(n,np.round(coords-mapping(move(n,SAMPLE),p),1).tolist(),flush=True)
@lru_cache(1)
def coefficients():
    with np.load(CAM/'table.npz') as file:
        return {int(n):file[n] for n in file.files}
def correction(n):
    rows=coefficients()
    keys=sorted(rows)
    a,b,t=window(keys,surface_at(n))
    return rows[a]*(1.-t)+rows[b]*t
def global_points(n,p):
    q=(p-P([960,408]))/900.
    x=q[...,0:1]
    y=q[...,1:2]
    u=correction(n).astype('float32')
    add=u[0]+u[1]*x+u[2]*y+u[3]*x*x+u[4]*x*y+u[5]*y*y
    return mapping(move(n,SAMPLE),p)+add
def screen_points(n,p):
    M=move(SAMPLE,n)
    q=mapping(M,p)
    for j in range(5):q+=mapping(M,p)-mapping(M,global_points(n,q))
    return q
if __name__=='__main__':transfer()
