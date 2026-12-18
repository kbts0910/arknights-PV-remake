"""CLOUDS / WILL GATHER. Track each impression against the painted ground.
A rolling stencil supplies the obscured fragments. The moving caption has
its own type, speckled green-grey keyline and a two-exposure ochre state.
"""
from rail import *
BEGIN=3400
STOP=3435
LEFT=789
RIGHT=1872
TOP=134
PERIOD=443.
LIVE=[n for n in range(BEGIN,STOP+1) if n not in HOLDS]
CAPTION=[322,362,372,380,386,391,395,397,399,401,402,403,404]+[405]*23
TYPESHAPE=(272,RIGHT-LEFT)
def lyric_center(n):return CAPTION[n-BEGIN]
def mono(b):return P(c.cvtColor(b,c.COLOR_BGR2GRAY))
def highpass(b):return b-blur(b,4.)
def rectmask(center):
    a=np.zeros((816,RIGHT-LEFT),np.float32)
    for l,r in [(1297,1409),(1444,1500)]:
        c.line(a,(l-LEFT,center),(r-LEFT,center),1.,36)
    a[center-35:center+36]=blur(a[center-35:center+36],3.1)
    return a
def keyline(base,n,f):
    src=mono(f[:,LEFT:RIGHT])
    ground=mono(display(0,n,base)[:,LEFT:RIGHT])
    d=ground-src
    width=np.maximum(13.,ground-17.)
    k=unit((129.-src)/69.)
    ink=unit((d-2.33)/width)*k
    ink*=1-rectmask(lyric_center(n))
    return ink,ground
def guess(n):
    knots={3400:279,3402:318,3404:341,3408:374,3417:409,3425:431,3430:460,3435:510}
    return nmap(n,knots)
def recognition():
    t=np.zeros(TYPESHAPE,np.float32)
    for center,span in [(992,317),(1309,360)]:
        c.ellipse(t,(center-LEFT,TOP),(107,107),0,29,29+span,1.,9,c.LINE_AA)
    for x in (1107,1446,1564):
        c.line(t,(x-LEFT,TOP-101),(x-LEFT,TOP+102),1.,10)
    return blur(t,3.8)
def band(ink,cy):
    return ink[cy-TOP:cy-TOP+TYPESHAPE[0]]
def locate(n,ink,t):
    expected=int(round(guess(n)))
    lo=max(TOP+2,expected-56)
    hi=min(816-TOP-9,expected+56)
    test=ink[lo-TOP:hi-TOP+TYPESHAPE[0]]
    response=c.matchTemplate(blur(test,1.5),t,c.TM_CCORR)
    return lo+int(np.argmax(response[:,0]))
def estimate(base):
    samples=[]
    weights=[]
    observed=[]
    centers={}
    t=recognition()
    for n,f in grab(LIVE,crop=False):
        ink,ground=keyline(base,n,f[132:948])
        cy=locate(n,ink,t)
        centers[n]=cy
        observed.append((n,u8(ink*255.)))
        samples.append(band(ink,cy).copy())
        weights.append(unit((band(ground,cy)-22.)/64.))
    stack=np.stack(samples)
    weight=np.stack(weights)
    visible=np.stack([1.-band(rectmask(lyric_center(n)),centers[n]) for n in LIVE])
    coverage=(stack*(.21+weight)).sum(0)/np.maximum(.05,((.21+weight)*visible).sum(0))
    # Thin serif tips are not visible against every dark cuff.
    prior=unit(.76*coverage+.26*np.sort(stack,axis=0)[-6])
    motions={}
    for n,small in observed:
        ink=P(small)/255.
        cy=locate(n,ink,blur(prior,1.65))
        if abs(cy-centers[n])>10:cy=centers[n]
        motions[n]=cy
        print(n,'baseline',centers[n],cy,flush=True)
    actual=P(np.stack([band(small,motions[n]) for n,small in observed]))/255.
    refined=.28*np.sort(actual,axis=0)[-5]+.72*actual.sum(0)/np.maximum(1.,visible.sum(0))
    prior=unit(.5*prior+.65*refined)
    save(MATS/'cloud_stencil.png',u8(prior*255.))
    np.savetxt(TRACK/'cloud.csv',np.int32([[n,motions[n]] for n in LIVE]),delimiter=',',fmt='%d')
    return motions,P(u8(prior*255.))/255.
def stencil(cam,base,motions,t):
    stencil_alpha=unit(t*1.18)
    envelope=smooth((blur(t,3.)-.016)/.14)
    for n,src in grab(LIVE,crop=False):
        ink,ground=keyline(base,n,src[132:948])
        cy=motions[n]
        center=lyric_center(n)
        reliable=unit((ground-19.)/43.)*(1.-rectmask(center))
        for k in (-1,0,1):
            y=int(round(cy+k*PERIOD))-TOP
            lo=max(y,0)
            hi=min(y+TYPESHAPE[0],816)
            if hi-lo<=0:continue
            idx=np.s_[lo-y:hi-y]
            active=ink[lo:hi]
            static=stencil_alpha[idx]
            gate=spread(envelope[idx],6)
            direct=unit(1.04*active)*gate
            trust=reliable[lo:hi]
            # Retain moving hatch density where it can be observed.
            coarse=blur(direct,3.6)
            support=unit((coarse-.025)/.13)
            a=static+(direct-static)*trust
            opaque=unit((ground[lo:hi]-58.)/52.)*(1.-rectmask(center)[lo:hi])
            signal=unit(1.02*active)
            a+=signal*opaque*support*(1.-gate)
            a=unit(a)
            pic=encode([20,18,17],a)
            name=('above','center','below')[k+1]
            cam.unique('cloud_'+name,109,n,pic,LEFT,132+lo)
def letters(cam):
    opts=[n for n in LIVE if n>=3402]
    observations=[]
    for n,f in grab(opts,crop=False):
        cy=132+lyric_center(n)
        observations.append(f[cy-30:cy+31,1262:1535].copy())
    mass=np.stack(observations)
    luminance=mass[:,:,:,1].astype('float32')
    med=np.median(luminance,axis=0)
    spread90=np.percentile(luminance,[15,85],axis=0)
    density=unit((med-120.)/117.)
    y,x=np.indices(density.shape,dtype=np.float32)
    islands=(((x>33.)&(x<150.))|((x>181.)&(x<243.)))&(y>19.)&(y<41.)
    density*=islands
    core=unit(1.04*density)
    save(MATS/'cloud_caption.png',matte(core))
    # A soft hand-scattered double outline, made independently from type.
    dist=np.full(core.shape,1e5,np.float32)
    for x0,x1 in [(1299,1407),(1445,1499)]:
        dx=np.maximum(0.,np.maximum(x0-(x+1262.),(x+1262.)-x1))
        dy=np.maximum(0.,np.abs(y-30.)-5.)
        dist=np.minimum(dist,np.sqrt(dx**2+dy**2))
    shadow=unit((20.-dist)/13.)
    tex=field(1505,core.shape)
    dry=smooth((.56+shadow*.51+.41*tex-.47)/.74)
    alpha=unit(smooth((.78*shadow+.17*dry+.31*tex-.39)/.28)*unit(shadow*3.)+.13*shadow)
    wing=smooth((19.-dist)/9.)
    for first,last,color in [(3400,3401,[73,114,215]),(3402,3435,[233,246,249])]:
        keys=[[n,1262,132+lyric_center(surface_at(n))-30,1.,1.,0.] for n in range(first,last+1)]
        contour=.56*core+.44*spread(core,1) if first==3400 else core
        cam.put('cloud_phrase_'+str(first),116,encode(color,contour),keys)
    keys=[[n,1262,132+lyric_center(surface_at(n))-30,1.,1.,0.] for n in range(3400,3436)]
    for n in LIVE:
        scatter=field(15120+n,core.shape)
        grain=smooth((.82*shadow+.40*scatter-.418)/.171)
        dry=unit(.073*shadow+grain*unit(3.1*shadow))
        cam.unique('cloud_charcoal',114,n,encode([83,88,80],dry*.96),1262,132+lyric_center(n)-30)
    cam.put('cloud_bloom',115,encode([161,165,145],wing*.082),keys)
def thunder(refit=True):
    base=canvas(0)
    if refit:motion,t=estimate(base)
    else:
        motion={int(n):int(y) for n,y in np.loadtxt(TRACK/'cloud.csv',delimiter=',')}
        t=P(read(MATS/'cloud_stencil.png'))/255.
    cam=Board()
    stencil(cam,base,motion,t)
    letters(cam)
    cam.marked('thunder')
    print('letter layers',len(cam.layers),flush=True)
if __name__=='__main__':thunder('--reuse' not in sys.argv)
