"""Analyse optical hand-offs jointly, allowing independent shutter vectors.
All fitting uses local gray gradients from the separated actor matrices.
Resulting controls are applied by rail.py and troupe.py.
"""
from troupe import *
from math import pi
import os
def prep(i,field):
    gray=c.cvtColor(field,c.COLOR_BGR2GRAY)
    return P(blur(gray,1.4))
def train(i,n,field,size,shift,speed):
    scale=FIELD[0]/size[0]
    M=optics(i,n).copy()
    M[0,2]+=shift[0]
    M[1,2]+=shift[1]
    A=transform(1./scale,-.5+.5/scale,-.5+.5/scale)
    small=A@M
    out=np.zeros(size[::-1],np.float32)
    shutter=np.arange(9,dtype=P)/9.-4./9.
    v=D([[0.,0.,speed[0]],[0.,0.,speed[1]],[0.,0.,0.]])
    for t in shutter:
        out+=c.warpAffine(field,(small+v*(t/scale))[:2],size,borderMode=c.BORDER_REPLICATE)
    return out/9.
def highpass(x):
    return x-blur(x,4.1)+.13*(blur(x,4.)-blur(x,16.))
def residual(i,n,fields,target,theta):
    size=target.shape[::-1]
    a=train(i,n,fields[i],size,theta[:2],theta[2:4])
    if len(theta)>5:
        b=train(i+1,n,fields[i+1],size,theta[4:6],theta[6:8])
        a=a+(b-a)*theta[8]*.01
    return highpass(a)-target
def optimize(i,n,fields,frame,both=True):
    theta=[]
    for j in range(i,i+1+int(both)):
        vel=velocity(j,n)
        dx,dy=(vel@np.linalg.inv(optics(j,n)))[:2,2]
        if j==4 and n==3547:dx,dy=-60.,-67.
        theta.extend([0.,0.,dx*.42,dy*.42])
    if both:theta.append(haze(i+1,n)*100.)
    initial=D(theta)
    v=D(theta)
    for scale in (6,3):
        size=(1920//scale,816//scale)
        crop=P(c.resize(frame,size,interpolation=c.INTER_AREA))
        target=highpass(crop)
        live=np.ones_like(crop)
        live[:,:345//scale]=live[:,1584//scale:]=0.
        live[:17//scale,:]=live[-17//scale:,:]=0.
        live[642//scale:777//scale,1064//scale:1497//scale]=0.
        def err(params):return residual(i,n,fields,target,params)
        steps=D([1.,1.,3.3,3.3]*int(1+both)+([4.] if both else []))
        lam=25./scale
        penalty=D([5.,5.,1.,1.]*int(1+both)+([50.] if both else []))/scale
        for itr in range(6):
            current=err(v)
            gradient=[]
            for dx in np.diag(steps):
                gradient.append(((err(v+dx)-err(v-dx))/(2*dx.max())).ravel())
            J=np.asarray(gradient)
            w=live/np.sqrt(1.+(current/(10.-.5*itr))**2.)
            W=J*w.ravel()[None,:]
            mat0=(W@J.T)+np.diag(penalty)
            rhs=W@current.ravel()+(v-initial)*penalty
            step=np.linalg.solve(mat0,rhs)
            v-=np.clip(step,-8.,8.)
            if both:v[-1]=np.clip(v[-1],initial[-1]-12.,initial[-1]+12.)
            if np.linalg.norm(step)<.125:break
    before=np.sum(live*np.abs(err(initial)))/live.sum()
    after=np.sum(live*np.abs(err(v)))/live.sum()
    print(n,np.round(initial,1).tolist(),np.round(v,2).tolist(),round(before,2),round(after,2),flush=True)
def solve():
    fields={i:prep(i,canvas(i)) for i in range(2,5)}
    for n,f in grab([3485,3502,3503,3504,3519,3520,3521,3522,3545,3546,3547],crop=False):
        i=2 if n<3510 else 3 if n<3530 else 4
        optimize(i,n,fields,c.cvtColor(f[132:948],c.COLOR_BGR2GRAY),3502<=n<=3522)
if __name__=='__main__':solve()
