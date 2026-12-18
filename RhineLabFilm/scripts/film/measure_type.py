"""Fit small typographic corrections, *not* part of a rebuild.

Adjust Noto's control points on a smooth, low-resolution deformation grid.
The number of on/off curve points, winding, counters, Bézier handles and
inter-glyph metrics are conserved. Only a private font instance is affected.
This reads two caption samples from the diagnostic cache produced by verify.
"""
from pathlib import Path
from collections import defaultdict
from fontTools.ttLib import TTFont
import numpy as np,cv2 as cv,json,os,sys
from timeline import ROOT,CUES
os.chdir(ROOT)
cv.setNumThreads(1)
N=8
EM=24.08525
REG=.69

def quadratics(g):
    # Map TrueType points onto a polygonal proof at five samples per curve.
    contours=[]
    previous=0
    eye=np.eye(len(g.coordinates))
    for stop in g.endPtsOfContours:
        run=list(range(previous,stop+1))
        points=[]
        for i,j in zip(run,run[1:]+run[:1]):
            points.append((eye[i],int(g.flags[i])&1))
            if not ((g.flags[i]|g.flags[j])&1):
                points.append(((eye[i]+eye[j])*.5,1))
        mark=next(k for k,p in enumerate(points) if p[1])
        seq=points[mark:]+points[:mark+1]
        curve=[]
        for i,(A,on) in enumerate(seq[:-1]):
            if not on:continue
            curve.append(A)
            B,d=seq[i+1]
            if not d:
                C=seq[i+2][0]
                for q in (.2,.4,.6,.8):curve.append(A*(1-q)**2+B*2*q*(1-q)+C*q*q)
        previous=stop+1
        contours.append(np.asarray(curve))
    return contours

def lattice(coords):
    # Smooth, local changes. There is no independent motion per edge point.
    u=np.linspace(0,1000,N)
    v=np.linspace(-100,850,N)
    x,y=coords.T
    q=np.exp(-.5*(((x[:,None]-u)/90)**2)[:,None,:]-.5*(((y[:,None]-v)/86)**2)[:,:,None])
    q=q.reshape((len(coords),-1))
    return q/q.sum(1,keepdims=True)

def smoothness():
    eye=np.eye(N*N).reshape(N,N,-1)
    rows=np.vstack([np.eye(N*N)*.46,*[np.diff(eye,axis=i).reshape(-1,N*N)*REG for i in [0,1]],
                    *[np.diff(eye,2,axis=i).reshape(-1,N*N)*.62 for i in [0,1]]])
    return np.kron(np.eye(2),rows)

def assemble(g):
    P=np.asarray(g.coordinates,dtype=float)
    L=lattice(P)
    paths=quadratics(g)
    X=np.vstack(paths)
    C=np.cumsum([len(p) for p in paths])
    R=np.concatenate([np.roll(k,-1,axis=0) for k in np.split(np.arange(len(X)),C[:-1])])
    return P,L,X,C,R

def sample(points,ends,w,h):
    s=10
    r=np.zeros((h*s,w*s),np.uint8)
    pts=np.int32(np.rint((points*s-1)*16))
    cv.fillPoly(r,np.split(pts,ends[:-1]),255,lineType=cv.LINE_AA,shift=4)
    g=cv.resize(r,(w,h),interpolation=cv.INTER_AREA).astype(float)/255.
    return cv.GaussianBlur(g,(0,0),.54)

def fit(g,pairs):
    P,L,X,C,R=assemble(g)
    H,W=pairs[0][0].shape
    flip=np.array([1.,-1.])
    start=P*flip*(EM/1000)
    M=smoothness()
    MT=M.T@M
    vec=np.zeros((N*N,2))
    prev=None
    def evaluate(coef,do_jac=False):
        result=[]
        jac=[]
        p=X@(start+L@coef)
        if do_jac:
            # The boundary integral of the point spread function gives
            # the change in pixel coverage under a small contour motion.
            edge=p[R]-p
            n=np.maximum(1,np.ceil(np.linalg.norm(edge,axis=1)*1.6).astype(int))
            j=np.arange(len(p)).repeat(n)
            t=((np.arange(len(j))-(n.cumsum()-n)[j]+.5)/n[j])[:,None]
            v=p[j]+edge[j]*t
            Q=X@L
            K=(Q[j]*(1-t)+Q[R[j]]*t)
            du,dv=edge[j].T/n[j]
            velocity=np.hstack((K*dv[:,None],K*-du[:,None]))
            off=np.array([(x,y) for x in range(-2,3) for y in range(-2,3)])
        for ref,shift in pairs:
            raw=sample(p+shift,C,W,H)
            err=raw-ref
            result.append(err[:,2:-2].ravel())
            if do_jac:
                uv=v+shift-.5
                ids=np.rint(uv).astype(int)[:,None,:]+off
                u,y=ids.transpose(2,0,1)
                inside=(2<=u)&(u<W-2)&(0<=y)&(y<H)
                src,which=np.where(inside)
                delta=ids[src,which]-uv[src]
                weight=.66
                kernel=np.exp(-np.sum(delta*delta,axis=1)/(2*weight*weight))/(2*np.pi*weight*weight)
                pix=(u[src,which]-2)+(W-4)*y[src,which]
                samples=np.zeros((H*(W-4),len(v)))
                samples[pix,src]=kernel
                jac.append(samples@velocity)
        if do_jac:return np.concatenate(result),np.vstack(jac)
        return np.concatenate(result)
    def norm(x):
        a=evaluate(x)
        d=M@x.T.ravel()
        return float(a@a+d@d*.061*len(pairs))
    old=norm(vec);best=old
    for i in range(16):
        residual,J=evaluate(vec,True)
        if i==0:
            probe=(J.T@residual).reshape(2,-1).T
            probe*=.11/max(np.abs(probe).max(),.0001)
            sign=1 if norm(probe)>norm(-probe) else -1
        J*=sign
        reg=.061*len(pairs)
        rhs=J.T@residual+reg*MT@vec.T.ravel()
        dv=np.linalg.solve(J.T@J+reg*MT+np.eye(J.shape[1])*.019,rhs).reshape(2,-1).T
        for speed in (1.,.48,.23,.11,.04):
            alt=np.clip(vec-dv*speed,-1.85,1.85)
            score=norm(alt)
            if score<best:vec,best=alt,score;break
        else:break
        if prev is not None and prev-best<.001:break
        prev=best
    delta=np.rint((L@vec)*(1000/EM)*flip).astype(int)
    # Protect narrow counters. Retain as much of the adjustment as
    # possible without allowing two edges of a glyph to cross.
    for gain in np.linspace(1.,0.,51):
        move=np.rint(delta*gain).astype(int)
        pts=X@(P+move)
        d=pts[R]-pts
        cross=d[:,None,0]*(pts[None,:,1]-pts[:,None,1])-d[:,None,1]*(pts[None,:,0]-pts[:,None,0])
        cut=(cross*cross[:,R])<-.0001
        if not np.any(cut & cut.T):return move,old,best
    raise ValueError('Self-intersection in base glyph')

def main():
    data=np.load('cache/inspection/source-text.npy','r')
    q=defaultdict(list)
    for a,z,k,txt in CUES:
        if k!='b':continue
        u=np.mean(data[(a+z)//2-3:(a+z)//2+4].astype(float),axis=0)/255.
        for i,ch in enumerate(txt):
            x=609.77+(i-.5*len(txt))*EM
            left=round(x)-2
            q[ch].append((u[11:43,left:left+28],np.array([x-left,25.19])))
    T=TTFont('assets/private/NotoSansSC-Medium.ttf')
    out={}
    for ch,records in q.items():
        g=T['glyf'][T.getBestCmap()[ord(ch)]]
        delta,initial,final=fit(g,records)
        print(ch,round(initial,2),round(final,2),abs(delta).max(),flush=True)
        out[ch]=delta.tolist()
    Path('assets/film/incident-type.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
if __name__=='__main__':main()
