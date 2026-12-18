"""An orthographic observer of the actual taking camera and its film gate.

World units and object matrices stay untouched. The monitor camera is free to
dolly around a stationary scene, independent of the camera in the film.
"""
from math import radians, sin, cos, pi
import numpy as np
from layout import CUTS,PROFILES
def unit(v):
    return v/max(np.linalg.norm(v),1.e-12)
def smooth(x,a,b):
    r=min(1.,max(0.,(x-a)/(b-a)))
    return r*r*(3.-2*r)
def mix(a,b,t):return a+(b-a)*t
def euler(theta,b):
    a=radians(theta);b=radians(b)
    return np.array([[cos(a),0.,-sin(a)],[-sin(a)*sin(b),cos(b),-cos(a)*sin(b)],
                     [sin(a)*cos(b),sin(b),cos(a)*cos(b)]])
def axes(hint,up=(0.,1.,0.)):
    v=unit(np.array(hint))
    x=unit(np.cross(up,v))
    return np.array([x,np.cross(v,x),v])
def pose(basis,centre):
    m=np.eye(4);m[:3,:3]=basis;m[:3,3]=-basis@centre
    return m
def ortho(scale):
    return np.diag([2/scale,32/(9*scale),-1./(6*scale),1.])
def target(k,f,c):
    if k=='visit':
        return 4. if f<673 else np.linalg.norm(c-[0.,0.,1.8])
    if k in ('reels','transfer'):return c[2]
    if k in PROFILES:return 6120.
    if k=='bound':
        if f>=5342:return np.linalg.norm(c)
        return np.interp(f,[5176,5214,5246,5270,5293,5308,5315,5320,5328,5342],
                          [130,113,92,43,28,22,35,141,245,419])
    if k=='corridor':return 1024.
    if k=='pills':return 5580.
    if k=='infusion':return c[2]+74.
    if k=='ink':return 4300.
    return 4500.
def witness(k,f,camera):
    # Pick an independent view for each physical table. Keep a stable
    # horizon for the sweep across the box library and the final crane.
    low,high=CUTS[k][:2]
    t=(f-low)/(high-low+1)
    wave=sin(t*pi)
    if k=='visit' and f>=673:
        a=radians(38+16*smooth(f,674,783)-10*smooth(f,894,1024))
        b=radians(23-8*smooth(f,713,857)+9*smooth(f,894,1024))
        right=np.array([cos(a),sin(a),0.])
        n=np.array([sin(a)*cos(b),-cos(a)*cos(b),sin(b)])
        return np.array([right,np.cross(n,right),n])
    if k=='bound':
        p=smooth(f,5295,5355)
        a=mix(60.,39.,p)-23*smooth(f,5370,5414)+8*smooth(f,5420,5750)
        b=mix(26.,9.,p)-4*smooth(f,5389,5416)+2*wave
        final=euler(a,b)
        if f>=5345:return final
        u=smooth(f,5230,5288);v=smooth(f,5288,5345)
        # The early shelf faces +Y. A second axis looks along the same
        # camera from the side as the macro rig rolls toward -Z.
        look=unit(mix(mix(np.array([.96,-.24,.394]),np.array([.864,-.44,.46]),u),final[2],v))
        hint=mix(mix(np.array([-.16,.96,-.23]),np.array([.31,.188,-.93]),u),final[0],v)
        right=unit(hint-look*hint.dot(look))
        return np.array([right,np.cross(look,right),look])
    if k=='corridor':return euler(61-7*t,24-6*t)
    if k in PROFILES:
        # The dossier is an actual stack. This oblique view lets the
        # tabs and the molecular inserts separate from the portrait.
        return euler(-20.3-8.6*wave+2*t,7.7+3*wave-2*t)
    if k=='infusion':return euler(44+15*t,18-6*t)
    if k in ('reels','transfer'):return euler(23.+9.*wave,10+4*t)
    return euler(22+9*wave-3*t,8+2*t)@camera[:3,:3].T
class Gate:
    def __init__(self,k,f,cam,scene,dg):
        self.k=k;self.f=f
        c=self.world=np.array(cam.matrix_world,dtype=float)
        self.view=np.linalg.inv(c)
        self.projection=np.array(cam.calc_matrix_camera(dg,x=1920,y=1080))
        self.eye=c[:3,3].copy()
        self.axes=c[:3,:3].copy()
        self.distance=target(k,f,self.eye)
        self.orthographic=cam.data.type=='ORTHO'
        self.lens=-cam.data.ortho_scale if self.orthographic else cam.data.lens
        # Use Blender's own gate corners. This includes animated shift
        # and the orthographic field of view of the pharmacy camera.
        p=np.array(cam.data.view_frame(scene=scene),float)
        if not self.orthographic:p*=self.distance/-p[:,2:3]
        p[:,2]=-self.distance
        self.corners=self.eye+p@self.axes.T
        self.focus=self.corners.mean(0)
        self.width=np.ptp(p[:,0])
        self.depth=max(self.distance*2.4,5.*self.width)
        self.side=witness(k,f,c)
        self.frame()
    def frame(self):
        k=self.k;f=self.f;R=self.side
        dots=[self.eye,self.focus,*self.corners]
        # Frame the subject as well as the camera. In the macro shots
        # the four viewfinder corners cover only a small part of the set.
        if k=='visit' and f>=673:
            dots.extend([[-12,-10,0],[12,9,1],[0,1,12]])
        if k=='bound':
            if f<5342:
                centre=mix(self.focus,np.zeros(3),smooth(f,5314,5342))
                w=245+144*smooth(f,5314,5342)
                dots.extend([centre+[w,0,0],centre-[w,0,0]])
            else:dots.extend([[448.,127.,0.],[-443.,-127.,0.],[0,209,0],[0,-206,0]])
        if k=='corridor':
            dots.extend([[-330,-460,-815],[1420,-241,-514],[455,-50,512]])
        box=np.array(dots)@R.T
        first=box[:,:2].min(0);last=box[:,:2].max(0)
        span=last-first
        d=max(span[0]*1.322,span[1]*2.438)
        if k=='bound' and f<5342:d=max(d,681+489*smooth(f,5302,5342))
        if k=='pills':d*=1.06
        self.scale=d
        # Leave space at the left for the back of the physical camera.
        mid=(first+last)*.5-np.array([-.031 if k in PROFILES else .034,.002])*d
        self.origin=R.T@np.r_[mid,box[:,2].mean()]
        if k=='bound' and f<=5348:
            tight=np.interp(f,[5176,5217,5230,5248,5261,5281,5308,5315,5321,5337,5348],
                            [587,469,411,360,245,165,139,171,561,946,1270])
            centre=self.eye+1.027*(self.focus-self.eye)
            ease=smooth(f,5328,5348)
            self.origin=mix(centre,self.origin,ease)
            d=mix(tight,d,ease)
            self.scale=d
        # Preserve a safe area for the illustrated lens barrel and for
        # the four registration brackets, including the fastest roll.
        anchor=self.origin.copy()
        Rxy=R[:2]*np.array([[1.],[-16./9.]])
        safe=np.array([[.11,.17]]+[[.034,.052]]*4)
        pivots=(np.array([self.eye,*self.corners])-anchor)@Rxy.T
        for _ in range(6):
            lo=np.max(pivots+(.5+safe)*d,axis=0)
            hi=np.min(pivots+(1.5-safe)*d,axis=0)
            if np.all(lo<=hi):break
            d+=max(lo-hi)*1.5
        offset=np.clip([d,d],lo,hi)-d
        self.origin=anchor+R[0]*offset[0]-R[1]*(offset[1]*9/16.)
        self.scale=d
        self.project=ortho(d)
        self.observer=pose(R,self.origin)
    def xy(self,world):
        a=(world-self.origin)@self.side.T
        return a[...,:2]*[1./self.scale,-16./(9*self.scale)]+.5
    def present(self):
        return {'f':self.f,'shot':self.k,'lens':round(self.lens,3),
                'eye':self.eye.round(5).tolist(),'focus':self.focus.round(5).tolist(),
                'camera':self.xy(self.eye).round(5).tolist(),
                'gate':self.xy(self.corners).round(5).tolist(),'span':round(self.scale,4)}
