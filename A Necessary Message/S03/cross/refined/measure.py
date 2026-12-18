"""Pressure measurement in the coordinates of a six-pass flat brush.
Recover how much of the outgoing paper is visible through each stroke.
The colored plates are procedurally drawn with independent exposure.
No film pixels are composited in the shot."""
from sample import *
MAP=D/'pressure';MAP.mkdir(exist_ok=True)
LOW=(80,34)
def soft(q):
    v=unit(q)
    return v*v*(3.-2.*v)
@lru_cache(1)
def axes():
    y,x=np.indices((816,1920),np.float32)
    return x,y,410.+.8660254*x-.5*y,.5*x+.8660254*y
def advance(n,k):
    return float(np.interp(n,list(k),list(k.values())))
def allow(n,k):
    x,y,u,v=axes()
    if n>=1107:return np.ones_like(v)
    def tail(a,b):
        return soft((u-a+85.)/130.)*soft((v-b+52.)/84.)
    lead=tail(advance(n,{1098:1150,1100:948,1103:607}),1284.)
    if n<1100:lead*=soft((1586.-v)/91.)
    if n>=1101:
        reverse=soft((advance(n,{1101:1162,1102:1356,1103:1545,1104:1593})+80.-u)/119.)*soft((v-1100.)/35.)*soft((1240.-v)/62.)
        lead=np.maximum(lead,reverse)
        lead=np.maximum(lead,tail(advance(n,{1101:1870,1102:1572,1103:1226,1104:1015,1105:884,1106:706}),985.))
    if n>=1105:
        reach=1128. if n==1105 else 1438.
        mark=soft((v-760.)/50.)*soft((reach-u+64.)/88.)
        lead=np.maximum(lead,mark)
    guard=blur(resize(k,(240,102)),2.8)
    return np.maximum(lead,soft((enlarge(guard,SHAPE)-.004)/.14))
def pressure(n,ref,oldref,oldart,target,k,p):
    # Observability of a dry bristle falls steeply in a dark garment or
    # a moving red ribbon. Bridge those regions from the shape of the fan.
    a=P(ref)
    b=P(oldref)
    d=b-target
    diff=b-a
    power=(d*d).sum(2)
    raw=unit((d*diff).sum(2)/(power+74.))
    q=blur(P(grey(ref)),.74)
    sure=unit((power-900.)/14800.)
    err=np.max(np.abs(diff-d*raw[:,:,None]),axis=2)
    stable=unit((P(grey(oldref))-60.)/97.)
    move=abs(P(grey(oldref))-P(grey(oldart)))
    agree=1./(1.+np.square(move/78.))
    conf=sure*(.19+.81*stable)*(.29+.71*agree)/(1.+np.square(err/63.))
    # Damp isolated flecks on the old paper, keep diagonally coherent gaps.
    size=(240,102)
    mean=blur(resize(conf,size),1.15)
    fan=blur(resize(raw*conf,size),1.15)/(mean+.0001)
    prior=unit(1.-(1.-k)*(1.-p*.82))
    known=soft((mean-.013)/.155)
    firm=enlarge(known,SHAPE)
    guess=unit(enlarge(fan,SHAPE)*firm+prior*(1.-firm))
    # Smooth the observation along the brush shaft, not across it.
    x,y,u,v=axes()
    def filter(a):
        return .65*a+.175*(c.remap(a,x+.93,y-.54,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)+c.remap(a,x-.93,y+.54,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE))
    local=filter(raw*conf)/(filter(conf)+.004)
    depth=unit((conf-.008)/.36)
    narrow=unit(blur(conf,.81)/.23)
    fine=unit(raw*.73+local*.27)
    measured=unit(guess+(fine-guess)*(.94*depth+.06*narrow))
    # In the backward stroke over the iris, the old white paper is
    # still in front of the incoming field at 1106.
    shield=allow(n,k)
    measured*=shield
    edge=soft((measured-.021)/.91)
    measured=.65*measured+.35*edge
    if n>=1107:
        force=soft((u-1280.)/215.)*soft((v-443.)/203.)
        force=np.maximum(force,soft((v-1008.)/185.))
        force=np.maximum(force,soft((u-advance(n,{1107:1490.,1108:1178.,1109:1001.,1110:816.}))/158.))
        measured=np.maximum(measured,.988*force)
    return unit(measured)
def combine(n,old,now,slate,k,area):
    v=P(slate[:,:,:3])
    w=P(slate[:,:,3])/255.
    if n<=1110:
        gloss=np.where(k>.023,unit(w/np.maximum(.023,k)),.81 if n<1107 else .57)
        if n<1105:gloss[:]=1.
        valid=(v.max(2)>2.)|(w>.02)
        # Missing pigment beyond the former cut is a dry slate pigment.
        v[~valid]=P([55.,51.,48.])
        pressure=area
        p=gloss*(1.-np.power(1.-pressure,.77))
        brush=unit((pressure-p)/np.maximum(.0007,1.-p))
        brush[pressure>.9995]=1.
        # Compensate for the common alpha channel on the backing card.
        tint=v+(v-P(now))*unit((gloss*pressure-p)/np.maximum(.01,p))[:,:,None]
        ink=u8(np.dstack([tint,p*255.]))
        coef=u8(brush*255.)
        b=P(coef)/255.
        out=c.blendLinear(old,now,1.-b,b)
    else:
        ink=slate.copy()
        coef=None
        out=now.copy()
    over(out,ink)
    return out,ink,coef
def analyse(n,ref,oldref):
    slate,dry=paper(n)
    k=P(dry)/255.
    p=P(slate[:,:,3])/255.
    a=old(n);b=now(n)
    if n<=1110:
        gloss=unit(p/np.maximum(.03,k))
        if n<1105:gloss[:]=1.
        colour=P(slate[:,:,:3])
        colour[colour.max(2)<3]=P([55.,51.,48.])
        target=blur(P(b)+(colour-P(b))*gloss[:,:,None],2.4)
        area=pressure(n,ref,oldref,a,target,k,p)
        save(MAP/f'pressure_{n}.png',u8(area*255.))
    else:area=np.ones_like(k)
    out,ink,brush=combine(n,a,b,slate,k,area)
    before=previous(n)
    def metric(im):
        return [c.absdiff(im,ref).mean(),c.absdiff(im[:,1000:],ref[:,1000:]).mean(),luma(im).mean()]
    print(n,'before after and reference Y',np.round([*metric(before),*metric(out),luma(ref).mean()],2),flush=True)
    if n in (1098,1102,1104,1105,1106,1107,1108,1109,1110):
        save(R/f'pressure_{n}.jpg',np.vstack([ref,before,out,c.cvtColor(u8(area*255.),c.COLOR_GRAY2BGR)]))
def run(ids):
    t=time.monotonic()
    for n,f in grab([1097,*ids],False):
        if n==1097:anchor=f[FRAME].copy()
        else:
            analyse(n,f[FRAME],anchor)
            print('elapsed',round(time.monotonic()-t,1),flush=True)
if __name__=='__main__':run([int(a) for a in sys.argv[1:]] or list(range(1098,1111)))
