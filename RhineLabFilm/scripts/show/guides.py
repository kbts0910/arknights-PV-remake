"""Vector viewport guides in world space. The camera body is a diagram,
drawn slightly oversize so that it reads at mobile video resolution.
"""
import numpy as np
from math import pi,cos,sin
GOLD=(1.,.657,.23)
MINT=(.741,.958,.662)
SLATE=(.083,.139,.169)
MILK=(.95,.989,.932)
def tint(col,a=1.):return (*col,a)
QUAD=(0,1,2,0,2,3)
class Lines:
    def __init__(self,gate):
        self.g=gate;self.groups=[]
    def add(self,points,c):
        arr=np.empty((len(points),6),'f')
        arr[:,:2]=points;arr[:,2:]=c
        self.groups.append(arr)
    def line(self,a,b,col,width=1.5):
        self.segments(np.array([a]),np.array([b]),col,width)
    def segments(self,a,b,col,width):
        factor=np.array([1792.,1008.])
        norm=(b-a)[:,::-1]*factor[::-1]*[-1.,1.]
        h=.5*width/np.maximum(.01,np.linalg.norm(norm,axis=1))
        q=h[:,None]*norm/factor
        self.add(np.stack([a+q,a-q,b-q,b+q],axis=1)[:,QUAD].reshape(-1,2),col)
    def trace(self,pts,col,width=1.5,cycle=False):
        pts=np.asarray(pts)
        if cycle:pts=np.concatenate((pts,pts[:1]),axis=0)
        if len(pts)>1:self.segments(pts[:-1],pts[1:],col,width)
    def fill(self,pts,col):
        pts=np.asarray(pts)
        a=pts[0]
        self.add(np.stack([np.broadcast_to(a,pts[1:-1].shape),pts[1:-1],pts[2:]],axis=1).reshape(-1,2),col)
    def dot(self,c,r,col):
        angles=np.arange(18)*pi/9
        self.fill(c+r*np.stack((np.cos(angles)/1792,np.sin(angles)/1008),axis=1),col)
    def gate(self,history):
        g=self.g
        eye=g.xy(g.eye)
        focus=g.xy(g.focus)
        ring=g.xy(g.corners)
        if len(history)>2 and np.linalg.norm(np.ptp(history,0))>g.scale*.004:
            trail=g.xy(np.array(history))
            self.trace(trail,tint(SLATE,.81),7.8)
            self.trace(trail,tint(GOLD,.87),3.1)
            for u in trail[::10]:
                if ((u>0)&(u<1)).all():self.dot(u,3.75,tint(GOLD,.99))
        if g.orthographic:
            # Parallel rays span the same rectangle at both ends.
            near=g.xy(g.corners+g.axes[:,2]*g.distance*.74)
            self.trace(near,tint(GOLD,.46),1.8,True)
            self.segments(np.tile(eye,(4,1)),near,tint(GOLD,.368),1.64)
        else:near=np.tile(eye,(4,1))
        for j in range(4):
            k=(j+1)%4
            self.fill([near[j],ring[j],ring[k],near[k]],tint(GOLD,.038))
        self.segments(near,ring,tint(SLATE,.31),4.95)
        self.segments(near,ring,tint(GOLD,.938),2.52)
        # Axis from the camera pivot to the shifted gate centre.
        u=np.arange(0.,1.,.024)[:,None]
        self.segments(eye+u*(focus-eye),eye+(u+.011)*(focus-eye),tint(MILK,.67),1.68)
        # White brackets remain visible against both charcoal and clay.
        self.trace(ring,tint(SLATE,.809),5.4,True)
        self.trace(ring,tint(MINT,.978),3.03,True)
        for j in (-1,1):
            ends=ring+.115*(np.roll(ring,j,0)-ring)
            self.segments(ring,ends,tint(SLATE,.77),9.)
            self.segments(ring,ends,tint(MINT),5.8)
        for dx,dy in ((.0076,0.),(0.,.0136)):
            off=np.array([dx,dy])
            self.line(focus-off,focus+off,tint(SLATE,.85),5.)
            self.line(focus-off,focus+off,tint(MINT),2.5)
        self.camera()
    def camera(self):
        g=self.g
        # Viewed from the camera, the optical axis is -Z.
        matrix=g.axes*(g.scale/1792.)
        layers=[]
        def mesh(points,faces,colors):
            world=g.eye+np.asarray(points)@matrix.T
            p=g.xy(world)
            z=(world-g.eye)@g.side[-1]
            for face,clr in zip(faces,colors):
                ix=list(face)
                layers.append((np.mean(z[ix]),p[ix],clr))
        def box(x,y,z,a,b,d,colors):
            pts=[[x+i*a*.5,y+j*b*.5,z+w*d*.5] for w in (-1,1) for j in (-1,1) for i in (-1,1)]
            faces=[[0,1,3,2],[4,5,7,6],[0,4,6,2],[1,5,7,3],[2,3,7,6],[0,1,5,4]]
            mesh(pts,faces,colors)
        def tube(z1,z2,r,r2,base,m=22):
            pts=[]
            for z,R in ((z1,r),(z2,r2)):
                pts.extend([[R*cos(2*pi*j/m),R*sin(2*pi*j/m),z] for j in range(m)])
            faces=[];col=[]
            for j in range(m):
                a=(j+1)%m
                faces.append([j,a,a+m,j+m])
                f=.689+.263*sin((j+.5)*2*pi/m)+.045*cos((j+.5)*4*pi/m)
                col.append(tuple(f*x for x in base))
            faces.append(list(range(m,2*m)));col.append(base)
            mesh(pts,faces,col)
        light=(1.,.803,.425);dark=(.685,.33,.083)
        amber=[dark,GOLD,dark,(.98,.518,.097),light,dark]
        shadow=[(.077,.096,.109),(.15,.185,.205),(.068,.093,.11),(.134,.17,.18),(.332,.36,.366),(.132,.145,.14)]
        box(0,-42,63,66,11,90,shadow)
        box(0,2,65,94,81,94,amber)
        box(0,2,111,85,61,8,shadow)
        box(0,2,116,68,44,3,[SLATE]*6)
        box(2,53,85,17,26,15,shadow)
        box(2,53,42,17,26,15,shadow)
        box(2,66,64,27,10,66,amber)
        box(52,2,70,15,51,52,shadow)
        box(47,36,90,11,6,18,[(1.,.28,.145)]*6)
        tube(-41,31,33,36,SLATE)
        tube(-25,-12,37,37,GOLD)
        tube(-64,-39,43,35,(.186,.21,.222))
        tube(-70,-61,44,44,GOLD)
        tube(-72,-70,38,38,SLATE)
        for z,p,c in sorted(layers,key=lambda x:x[0]):
            self.fill(p,tint(c))
        # A small live tally and viewfinder registration mark on the back.
        back=g.xy(g.eye+matrix@[0,2,119])
        if g.axes[:,2].dot(g.side[2])>.055:
            self.dot(back,7.9,tint(GOLD));self.dot(back,4.5,tint(SLATE))
            t=g.xy(g.eye+np.array([[-27,15,119],[27,15,119],[27,-12,119],[-27,-12,119]])@matrix.T)
            for step in [-1,1]:
                self.segments(t,t+.19*(np.roll(t,step,0)-t),tint(MILK,.79),1.5)
    def data(self):
        return np.concatenate(self.groups,axis=0) if self.groups else np.empty((0,6),'f')
