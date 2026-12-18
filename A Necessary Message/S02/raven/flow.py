from source import *
def bright_mask(a):return cv.GaussianBlur(np.clip((a.astype('float32')-225)/23,0,1),(7,7),1.3)
def dark_mask(a):return cv.GaussianBlur(np.clip((153-a.astype('float32'))/47,0,1),(7,7),1.5)
def align(m,target,start=None):
    crit=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,25,1e-5)
    if start is None:start =np.eye(2,3,dtype='float32')
    try:return cv.findTransformECC(m,target,start.copy(),cv.MOTION_AFFINE,crit,None,5)
    except:return 0,start
def center(t):
    v=t[:,2]+(t[:,:2]-np.eye(2))@np.float32([480,140])
    return [t[0,0],t[1,1],t[0,1],t[1,0],*v]
def measure():
    ref=next(grab([729],True))[1]
    A=np.s_[35:231,115:843]
    def small(m):return cv.resize(m,(960,280),interpolation=cv.INTER_AREA)
    title=small(bright_mask(ref))
    txt=title[A].copy()
    txt[txt<.52]=0
    braid=small(dark_mask(ref))
    pt=np.eye(2,3,dtype='float32');pb=pt.copy()
    stats=[];frames=[]
    for n,y in grab(range(618,816),True):
        t=small(bright_mask(y));b=small(dark_mask(y))
        bt,pt2=align(txt,t[A],pt)
        if bt>.45:pt=pt2.copy()
        pt2[:,2]+=np.array([115,35])-pt2[:,:2]@np.array([115,35])
        bb,pb2=align(braid,b,pb)
        if bb>.44:pb=pb2.copy()
        bbE,pbE=align(braid,b)
        if bbE>bb:pb=pbE.copy()
        stats.append([n,bt,*center(pt2),bbE,*center(pbE)])
        frames.append(cv.resize(b,(240,70),interpolation=cv.INTER_AREA))
    np.savetxt(str(QA/'flow.csv'),stats,fmt='%.6f',delimiter=',')
    q=np.array(frames)
    for lag in range(1,40):
        samples=q[685-618:760-618-lag]
        err=np.mean(abs(samples-q[685-618+lag:760-618]))
        print(lag,round(err,4))
    np.save(str(QA/'meas.npy'),q)
if __name__=='__main__':measure()