"""Finish optical calibration, independently of letter and flame motion."""
from motion import *
from anchor import gray_and_valid
def resolve_wide(preliminary):
    seed=frames([REF])[REF]
    basis,mask=gray_and_valid(seed,REF)
    confidence=[]
    for n,frame in grab(range(4282,4328),crop=False):
        start=preliminary[n]
        if n in HOLDS:
            preliminary[n]=preliminary[n-1].copy()
            continue
        if n==REF:continue
        y,valid=gray_and_valid(frame,n)
        expected=warp(basis,start)
        permit=valid & warp(mask,start)
        permit=shrink(permit,10)
        pts=c.goodFeaturesToTrack(expected,900,.001,11.,mask=permit,blockSize=5)
        if pts is None or len(pts)<20:continue
        settings=dict(winSize=(33,33),maxLevel=2,criteria=(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,32,.012))
        q,ok,loss=c.calcOpticalFlowPyrLK(expected,y,pts,None,**settings)
        back,ok2,loss2=c.calcOpticalFlowPyrLK(y,expected,q,None,**settings)
        good=((ok>0)&(ok2>0)&(loss<23.)&(loss2<23.))[:,0]
        good&=np.linalg.norm(pts-back,axis=2)[:,0]<1.75
        pairs=np.hstack((pts[good,0],q[good,0]))
        if len(pairs)<15:continue
        corr=link(pairs,tr(),True,8.)
        corr=link(pairs,corr,True,2.)
        if abs(corr[0,0]-1.)>.009 or np.linalg.norm(corr[:2,2])>13.:continue
        new=corr@start
        error=np.linalg.norm(points(corr,pairs[:,:2])-pairs[:,2:],axis=1)
        confidence.append([n,len(pairs),*values(start),*values(new),np.median(error)])
        preliminary[n]=new
        if n%4==0 or len(pairs)<100:print('stable',n,len(pairs),np.round(values(corr),4).tolist(),round(float(np.median(error)),3),flush=True)
    np.savetxt(TRACK/'wide_corrections.csv',D(confidence),delimiter=',',fmt='%.8f',
        header='n,ties,s0,x0,y0,s,x,y,median_error')
def focus(preliminary):
    data=np.loadtxt(TRACK/'anchor.csv',delimiter=',')
    curves={}
    original={n:pose.copy() for n,pose in preliminary.items()}
    for row in data:
        ref,n=map(int,row[:2])
        curves.setdefault(ref,{})[beat(n)]=row[2:4]
    # Absolute corrections across the very fast vertical pass. Where the
    # central WORDS fully obscures the stonework, follow the stable side.
    curves[4327].update({beat(4248):D([2.4,5.6]),beat(4251):D([2.,16.]),beat(4252):D([5.,48.])})
    curves[4282].update({beat(4125):D([-2.53,.16]),beat(4126):D([-2.5,.15]),
                         beat(4134):D([-.22,1.48]),beat(4148):D([-.06,.55])})
    for ref,ranges in [(4282,range(4122,4210)),(4209,range(4210,4229)),(4327,range(4229,4282))]:
        rel=np.linalg.inv(original[ref])@preliminary[ref]
        for n in ranges:
            xy=sample(curves[ref],beat(n))
            M=mat(*xy)@original[n]@rel
            preliminary[n]=M
            if n in HOLDS:preliminary[n]=preliminary[n-1].copy()
def solve():
    pre={n:r.copy() for n,r in load_table(TRACK/'prelim.csv').items()}
    source={n:r.copy() for n,r in pre.items()}
    data=np.loadtxt(TRACK/'anchor.csv',delimiter=',')
    resolve_wide(pre)
    # Corrections are expressed relative to each anchor as originally set.
    wr={n:r.copy() for n,r in pre.items()}
    for n in (4282,4327):pre[n]=source[n]
    focus(pre)
    for n in range(4282,4328):pre[n]=wr[n]
    for n in HOLDS:pre[n]=pre[n-1].copy()
    carpet(LENSES,pre)
if __name__=='__main__':solve()
