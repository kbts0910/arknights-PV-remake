"""A two-dimensional heat-lens mesh.

The optical distortion is extremely slight. Fit one to two pixel
local motions from normalized gradients, remove lettering from the
fit, and regularize in unpainted paper. Units are cinema pixels.
"""
from atlas import *
STEP_W,STEP_H=120,35
LATTICE=(STEP_W,STEP_H)
SAMPLE=(960,278)
def shrink2(f):
    return c.resize(f,SAMPLE,interpolation=c.INTER_AREA)
def small(f):
    return c.resize(f,LATTICE,interpolation=c.INTER_AREA)
def zoom(f,size=SAMPLE):
    return c.resize(f,size,interpolation=c.INTER_CUBIC)
def sharpened(f):
    return P(shrink2(grey(f)))
def normalized(a,d):
    base=blur(a,d)
    mid=blur(a,d+4.7)
    peak=base-mid
    return peak/np.sqrt(36.+blur(peak*peak,4.6))
def slope(q):
    return c.Sobel(q,c.CV_32F,1,0,ksize=3,scale=.125),c.Sobel(q,c.CV_32F,0,1,ksize=3,scale=.125)
def interpolate(q,m):
    return c.remap(q,m,None,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
@lru_cache(maxsize=2)
def grid(w=960,h=278):
    return np.dstack(coords(h,w))
def tensor(a,b,u,m):
    dx,dy=slope(a)
    inv=grid()+zoom(m)*.5
    fit=interpolate(np.dstack((a,dx,dy)),inv)
    err=b-fit[:,:,0]
    x=fit[:,:,1]
    y=fit[:,:,2]
    gain=1./(1.+(err/.89)**2)
    w=gain*u
    # Decimate moments after averaging over half the width of
    # the grid. The second pass regularizes neighbouring nodes.
    def g(v):return blur(small(v*w),.67)
    aa=g(x*x)
    bb=g(x*y)
    cc=g(y*y)
    tx=g(x*err)
    ty=g(y*err)
    reg=.00028+.031*(aa+cc)
    A=aa+reg
    C=cc+reg
    determinant=A*C-bb*bb
    delta=np.dstack(((C*tx-bb*ty)/determinant,(A*ty-bb*tx)/determinant))
    return np.clip(delta,-1.,1.)
def heat(n,panel,frame,cover=None):
    a=sharpened(panel)
    b=sharpened(frame)
    domain=unlettered(n)
    bare=shrink2(domain)
    support=bare if cover is None else shrink2(cover)
    window=P(np.arange(SAMPLE[1]))
    strength=smooth((window-3.)/9.)*smooth((274.-window)/9.)
    permit=unit(support)*strength[:,None]
    m=np.zeros((STEP_H,STEP_W,2),np.float32)
    for d,count,v in [(1.55,2,1.56),(.67,2,1.45)]:
        src=normalized(a,d)
        dst=normalized(b,d)
        for j in range(count):
            m+=v*tensor(src,dst,permit,m)
            m=.86*m+.14*blur(m,.89)
    if cover is None:
        # When the whole lyric corridor was excluded, carry the
        # heat across it smoothly for development of the sharp atlas.
        r=smooth((blur(small(bare),.69)-.02)/.45)
        a=blur(m*r[:,:,None],1.9)/np.maximum(.001,blur(r,1.9))[:,:,None]
        m=m*r[:,:,None]+a*(1.-r[:,:,None])
    return np.clip(m,-5.4,5.4)
def bend(f,m,inverse=False,smoothness=c.INTER_CUBIC):
    h,w=f.shape[:2]
    g=grid(w,h)
    if inverse:
        low=grid(w,h)-zoom(m,(w,h))
        path=g-interpolate(zoom(m,(w,h)),low)
    else:path=g+zoom(m,(w,h))
    return c.remap(f,path,None,smoothness,borderMode=c.BORDER_REPLICATE)
def improve(panel,frame,m,n):
    a=unlettered(n)
    b=grey(panel)
    r=grey(frame)
    x=bend(b,m)
    def metric(q):
        error=P(c.absdiff(q,blur(q,4.)))
        return float((a*error).sum()/a.sum())
    k=metric(c.subtract(P(r),P(b)))
    q=metric(c.subtract(P(r),P(x)))
    return round(k,3),round(q,3),round(q/k,3)
def acquire():
    notes={}
    master=read(MATS/'block.png')
    for i,(n,frame) in enumerate(shots(book())):
        panel=view(master,n)
        nodes=heat(n,panel,frame)
        notes[str(n)]=nodes
        if i%5==0 or n==END:
            print(n,improve(panel,frame,nodes,n),'shift',np.round(np.percentile(np.abs(nodes),[50,95,99]),2),flush=True)
    np.savez_compressed(TRACK/'tremor.npz',**notes)
if __name__=='__main__':acquire()
