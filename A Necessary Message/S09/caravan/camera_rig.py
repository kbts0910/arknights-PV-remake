"""Calibrate the five optical moves against a common unlettered drawing.
World coordinates refer to the active gate in F3630. All drawing layers
have independent positions, but share the same measured camera by default.
"""
from painter import *
from baseline import REF
import csv
D=np.float64
CUTS=[(3400,3435,3417),(3436,3484,3452),(3485,3504,3496),(3502,3522,3513),(3519,3548,3531)]
ORIGIN=D([1003.5,348.])
STARTING=[(4.5,-4434.,-189.77),(2.0618,-1015.55,-317.36),(3.804,-4388.23,175.6),
          (5.134,-4613.8,-106.8),(2.9326,-548.5,-26.76)]
SEQUENCE=['advance','banner','sword','visor','hand']
def beat(n):return n-sum(v<=n for v in HOLDS)
def transform(scale,x,y):
    return D([[scale,0.,x],[0.,scale,y],[0.,0.,1.]])
def fields(M):return [float(M[0,0]),float(M[0,2]),float(M[1,2])]
def zoom(s,n):
    if s==1:return 2.0618-.003984*(beat(n)-beat(3452))
    return STARTING[s][0]
def initial_maps():
    table=np.genfromtxt(TRACK/'survey.csv',delimiter=',',names=True)
    rows={int(r['f']):r for r in table}
    grids={}
    for i,(a,b,ref) in enumerate(CUTS):
        maps={ref:transform(*STARTING[i])}
        def relative(n):
            row=rows[n]
            xy=D([row['body_dx'],row['body_dy']])
            h=1.
            if i==0:
                v=np.load(TRACK/'steps.npz')[str(n)]
                xy=D([0.,np.median(v[:,3]-v[:,1])])
            if i==1:h=zoom(i,n)/zoom(i,n-1)
            if i==2 and n==3504:xy=D([-84.,-24.])
            if i==3:
                fixes={3503:[61.,17.],3504:[48.,14.],3520:[54.,26.],
                       3521:[68.,34.],3522:[87.,43.]}
                xy=D(fixes.get(n,xy))
            if i==4:
                if n<=3539:h=float(row['body_scale'])
                if n in (3520,3521):
                    xy=D([-62.,9.] if n==3521 else [-79.,8.])
                    h=.993
            return transform(h,*(xy+ORIGIN*(1.-h)))
        for n in range(ref+1,b+1):maps[n]=relative(n)@maps[n-1]
        for n in range(ref-1,a-1,-1):maps[n]=np.linalg.inv(relative(n+1))@maps[n+1]
        if i==4:maps[3548]=transform(2.8493,-935.31,-250.43)
        grids[i]=maps
    return grids
def reduced(pic):
    return c.cvtColor(c.resize(pic,(640,272),interpolation=c.INTER_AREA),c.COLOR_BGR2GRAY)
def criteria(a,b,d=28):
    return dict(winSize=(d,d),maxLevel=2,criteria=(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,28,.013))
def pairs(a,b,known):
    seeds=c.goodFeaturesToTrack(a,800,.002,8.,mask=known,blockSize=5)
    if seeds is None or len(seeds)<12:return [],[]
    guess=seeds.copy()
    nxt,ok,loss=c.calcOpticalFlowPyrLK(a,b,seeds,guess,**criteria(a,b))
    ret,ok2,loss2=c.calcOpticalFlowPyrLK(b,a,nxt,None,**criteria(a,b))
    good=((ok>0)&(ok2>0)&(loss<21.)&(loss2<21.))[:,0]
    good&=np.linalg.norm(seeds-ret,axis=2)[:,0]<1.52
    return seeds[good,0],nxt[good,0]
def robust(a,b,scale=True,tolerance=2.1):
    if len(a)<5:return np.eye(3),0,100.
    p,q=D(a),D(b)
    if scale:
        h,use=c.estimateAffinePartial2D(P(a).copy(),P(b).copy(),method=c.RANSAC,ransacReprojThreshold=tolerance)
        ok=use[:,0]>0 if h is not None else np.ones(len(a),bool)
    else:ok=np.linalg.norm((q-p)-np.median(q-p,axis=0),axis=1)<tolerance
    if ok.sum()<4:return np.eye(3),0,100.
    for radius in (tolerance,tolerance*.73,tolerance*.53):
        a0,b0=p[ok].mean(0),q[ok].mean(0)
        if scale:
            u=p[ok]-a0;v=q[ok]-b0
            h=float(np.sum(u*v)/max(1.,np.sum(u*u)))
        else:h=1.
        xy=np.median(q[ok]-p[ok]*h,axis=0)
        err=np.linalg.norm(q-p*h-xy,axis=1)
        next=err<radius
        if next.sum()<4:break
        ok=next
    return transform(h,*xy),int(ok.sum()),float(np.median(err[ok]))
def allowed(n,shot):
    mask=np.ones((272,640),np.uint8)*255
    mask[:6]=0
    mask[-6:]=0
    if shot==0:
        mask[44:,287:529]=0
    else:
        mask[:,:108]=0
        mask[:,536:]=0
        if shot==1 and 3453<=n<=3480:mask[72:178]=0
        if shot>=2:mask[214:261,362:499]=0
    return mask
def register(guide,view,known,guess,shot,n):
    # Half-pixel offsets preserve the centres through a 3x reduction.
    A=transform(1./3.,-1./3.,-1./3.)
    W=A@guess
    stable=warp(guide,W,(640,272),border=c.BORDER_REPLICATE)
    invalid=warp(np.ones(guide.shape,np.uint8),W,(640,272))
    keep=known*invalid
    p,q=pairs(stable,view,keep)
    corr,h,loss=robust(p,q,shot==4 and n<=3539,2.8)
    if h<8 or abs(corr[0,0]-1.)>.039 or np.linalg.norm(corr[:2,2])>38:
        corr=np.eye(3)
    return np.linalg.inv(A)@corr@W,h,loss
def precise(anchor,frame,known,relative,scale):
    stable=warp(anchor,relative)
    use=c.resize(known,(1920,816),interpolation=c.INTER_NEAREST)
    coverage=warp(np.full_like(anchor,255),relative)
    use&=shrink(coverage,17)
    p,q=pairs(stable,frame,use)
    corr,h,loss=robust(p,q,scale,2.1)
    if h<15 or abs(corr[0,0]-1.)>.012 or np.linalg.norm(corr[:2,2])>12.:
        corr=np.eye(3)
    return corr@relative,h,loss
def measure():
    guide=c.cvtColor(frames([REF])[REF][132:948],c.COLOR_BGR2GRAY)
    raw=initial_maps()
    poses=frames([z[2] for z in CUTS])
    anchor={}
    for index,(a,b,r) in enumerate(CUTS):
        mono=c.cvtColor(poses[r][132:948],c.COLOR_BGR2GRAY)
        M,j,e=register(guide,reduced(poses[r][132:948]),allowed(r,index),raw[index][r],index,r)
        print('anchor',index,r,np.round(fields(M),4).tolist(),j,round(e,4),flush=True)
        anchor[index]=M,mono
    rows=[]
    for n,f in grab(range(START,END+1),crop=False):
        frame=f[132:948]
        view=reduced(frame)
        mono=c.cvtColor(frame,c.COLOR_BGR2GRAY)
        for i,(a,b,ref) in enumerate(CUTS):
            if not a<=n<=b:continue
            known=allowed(n,i)
            model,h,err=register(guide,view,known,raw[i][n],i,n)
            base,flat=anchor[i]
            rel=model@np.linalg.inv(base)
            final,j,loss=precise(flat,mono,known,rel,i==4 or i==1)
            if n==ref:final=np.eye(3)
            H=final@base
            rows.append([i,n,*fields(H),h,err,j,loss,*fields(model),*fields(raw[i][n])])
            if n%5==0 or j<45:print(i,n,np.round(fields(H),4).tolist(),h,j,round(loss,4),flush=True)
    data=np.float64(rows)
    np.savetxt(TRACK/'measured.csv',data,delimiter=',',fmt='%.9f',
        header='shot,frame,s,x,y,world_count,world_err,local_count,local_err,wide_s,wide_x,wide_y,init_s,init_x,init_y')
if __name__=='__main__':measure()
