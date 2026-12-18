"""Link local flow to a common unlettered plane.
Where blur temporarily erases all correspondences, motion passes
through the neighbouring guide points instead of following the type.
"""
from lenses import *
from survey import similarity
def observations():
    data=np.loadtxt(TRACK/'survey.csv',delimiter=',')
    return {int(row[0]):row for row in data}
def refit(chain,a,b,source,anchor):
    left=anchor
    for n in range(a+1,b+1):
        left=chain[n]@left
        source[n]=left
def connect(steps,first,last,frame,anchor,records):
    records[frame]=anchor
    for n in range(frame+1,last+1):
        records[n]=steps[n]@records[n-1]
    for n in range(frame-1,first-1,-1):
        records[n]=np.linalg.inv(steps[n+1])@records[n+1]
def link(v,guess,zoom=False,tol=3.):
    if len(v)<8:return guess
    a,b=D(v[:,:2]),D(v[:,2:])
    predicted=points(guess,a)
    good=np.linalg.norm(predicted-b,axis=1)<tol
    if good.sum()<6:return guess
    result=guess
    for radius in (tol,tol*.77,tol*.56):
        x,y=a[good],b[good]
        x0,y0=x.mean(0),y.mean(0)
        dx,dy=x-x0,y-y0
        scale=float((dx*dy).sum()/max(.00001,(dx*dx).sum())) if zoom else guess[0,0]
        offset=np.median(y-x*scale,axis=0)
        result=tr(scale,*offset)
        delta=np.linalg.norm(a*scale+offset-b,axis=1)
        nxt=delta<radius
        if nxt.sum()<6:break
        good=nxt
    return result
def calculate_steps():
    rows=observations()
    steps={}
    with np.load(TRACK/'steps.npz') as tracks:
        for n,row in rows.items():
            moving=(n>=4283 or 4257<=n<=4281)
            zoom=row[8] if moving else 1.
            guess=doll(zoom,*row[12:14])
            default=link(tracks[str(n)],guess,moving)
            if n in HOLDS:default=tr()
            steps[n]=default
    return steps
def physical(steps):
    r={}
    s=1.47307
    # Long downwards pass through the cloak and up into the eyes.
    for n,x,y in [
        (4123,-29.,17.),(4124,-24.,18.),(4125,-21.,19.8),(4126,0.,0.),
        (4127,-19.,24.),(4128,-16.43,29.86),(4129,-14.9,39.8),
        (4145,-4.04,5.56),(4146,-3.83,4.99),(4147,-3.62,4.16),(4148,-3.47,3.18),
        (4149,-3.26,2.18),(4150,-3.05,1.46)]:
        steps[n]=tr(1.,x,y)
    connect(steps,4122,4129,4128,tr(s,-562.25,-716.87),r)
    connect(steps,4133,4184,4172,tr(s,-767.25,172.30),r)
    # Speed peaks just before the first complete view of the face.
    travel=r[4133]-r[4129]
    for n,tx,ty in [(4130,.285,.122),(4131,.55,.367),(4132,.788,.771)]:
        r[n]=r[4129]+travel*np.array([[0.,0.,tx],[0.,0.,ty],[0.,0.,0.]])
    # Match the two cuts at successively larger magnifications.
    connect(steps,4185,4195,4195,tr(1.8,-816.45,-442.98)@r[4172],r)
    connect(steps,4196,4209,4209,tr(1.4644,-451.56,-253.71)@r[4195],r)
    for n,x,y in [(4211,43.,-92.),(4222,72.,68.),(4223,108.,63.),(4225,150.,53.),
                  (4226,188.,44.),(4227,249.,29.),(4228,310.,10.)]:
        steps[n]=tr(1.,x,y)
    connect(steps,4210,4228,4216,tr(3.649,-2044.67,-988.07)@r[4209],r)
    # Castle pass, briefly obliterated by the middle column of lettering.
    for n,x,y in [(4230,148.,14.),(4231,80.,6.5),(4232,48.7,4.7),(4233,33.,4.2),
                  (4234,25.1,4.65),(4235,21.2,4.8),(4236,17.,5.4),(4237,14.,5.7),
                  (4238,11.9,6.6),(4239,9.9,7.6),(4240,8.2,8.55),(4241,7.3,9.34),
                  (4242,6.6,10.4),(4243,6.,11.6),(4244,5.38,13.5),(4245,4.91,16.9),
                  (4246,4.65,20.9),(4247,4.66,26.),(4248,5.25,33.),
                  (4250,7.,45.),(4251,10.,69.),(4252,14.,145.),(4253,13.,139.)]:
        steps[n]=tr(1.,x,y)
    connect(steps,4229,4281,4232,tr(1.9338,852.79,-519.47),r)
    # Reprise in long shot. F4284 is obscured by a white typographic wipe.
    connect(steps,4285,4327,REF,tr(),r)
    r[4282]=tr(1.24360,-234.75,-136.24)
    r[4283]=steps[4283]@r[4282]
    r[4284]=blend(r[4283],r[4285],.546)
    return r
def solve():
    records=physical(calculate_steps())
    carpet(TRACK/'prelim.csv',records)
    for n in [4122,4127,4128,4133,4134,4143,4151,4172,4184,4185,4195,4196,4209,4216,4228,
              4229,4232,4235,4246,4251,4253,4260,4272,4281,4282,4283,4284,4285,4290,4310,4325,4327]:
        print(n,np.round(values(records[n]),4).tolist(),np.rint(world_box(records[n])).astype(int).tolist())
if __name__=='__main__':solve()
