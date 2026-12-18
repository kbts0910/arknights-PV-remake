"""Exposure, gate and lens treatment for the Haydn and microscope inserts."""
from lens import *
from sweep import ringing

@lru_cache(maxsize=1)
def vial_optics():
    x=(X-958)/960
    y=(Y-516)/540
    # Barrel distortion is almost zero over the front row, rising rapidly
    # near the mirror-finished cap at frame right.
    zoom=(1.-.034*(x**4+y*y*x*x))
    u=958+(X-958)*zoom
    v=516+(Y-516)*zoom-9.5*x**4
    u=(u.clip(0,1919)).astype('float32')
    v=(v.clip(144,931)).astype('float32')
    aberration=x**5*5.94+0*y
    corner=clip(np.abs(x)**3*1.4+.56*spot(806,275,83,174)+.41*spot(1111,346,113,294)+.78*spot(1610,531,133,459))
    light=(.21*spot(99,655,277,591)+.31*spot(773,397,117,336)+.13*spot(1140,532,153,524)+.33*spot(1618,497,171,589))
    pool=spot(35,896,303,347)
    top=spot(1658,193,224,243)
    return u,v,aberration,corner,light,pool,top

def infusion(a,f):
    # Keep the title readable after treating the vials. Use a feathered
    # luminance key on the native black lettering in front of the glass.
    region=np.s_[527:596,130:602]
    title=a[region].copy()
    weight=smooth((217-title[:,:,1].astype('float32'))/53)
    # Replace small dark type only in the lens pass.
    a[region]=blend(title,cv.morphologyEx(title,cv.MORPH_CLOSE,np.ones((13,13),'uint8')),weight)
    u,v,fringe,corner,light,pool,top=vial_optics()
    b=remap(a,u,v)
    b=rgb(b,fringe)
    b=blend(blur(b,.9),blur(b,3.53),corner)
    b=look(b,[0,60,119,157,191,221,237,245,255],[0,47,102,136,179,214,235,244,255],(2.36,1.29,-1.92))
    b=wash(b,(253,253,255),light)
    b=cv.add(b,cv.cvtColor(to8(11*top+8*pool),cv.COLOR_GRAY2BGR))
    b=wash(b,(233,253,255),clip(top*.565+pool*.686))
    # A soft strip light blooms diagonally across the milled cap.
    b=halo(b,.082,227,13.4)
    b=wash(b,(236,233,236),spot(1279,539,282,635)*.16)
    b[region]=blend(b[region],blur(title,.44),weight)
    return gate(b,144,932)

@lru_cache(maxsize=1)
def pill_optics():
    left=spot(772,461,384,610)
    joint=spot(1184,392,127,202)
    glare=spot(947,676,154,179)
    bloom=spot(1375,921,169,124)
    light=clip(.183*left+.31*joint+.302*glare+.11*bloom+.108*spot(1462,175,528,353))
    vis=clip(spot(1761,351,199,323)+spot(1390,445,194,279))
    return light,vis

def pills(a,f):
    rect=np.s_[463:545,74:565]
    title=a[rect].copy()
    light,film=pill_optics()
    a=look(a,[0,32,72,109,151,198,231,254,255],[0,23,64,125,171,204,230,255,255],(1.15,.03,.08))
    # Darken the left edge of the white caps very slightly.
    e=spot(1505,209,463,169)*smooth((a[:,:,1].astype('float32')-219)/21.)
    a=cv.subtract(a,cv.cvtColor(to8(e*9),cv.COLOR_GRAY2BGR))
    # White light wraps around the horizontal bottle, the side of the
    # standing jar and the loose capsule at the bottom of the frame.
    a=wash(a,(255,253,255),light)
    a=blur(a,.72)
    a=blend(a,blur(a,1.71),film*.28)
    a=halo(a,.136,202,21)
    a[rect]=blend(a[rect],blur(title,.4),smooth((239.-title[:,:,1])/16.))
    a=gate(a,144,933)
    return malfunction(a,f) if f>=6878 else a

def malfunction(a,f):
    n=f-6878
    rng=np.random.default_rng(f)
    vertical=[1,37,45,-44,-5,-7,16,19][n]
    bow=[0,0,0,.01,.013,.068,.08,.071][n]
    scale=[1.,.998,1.,.982,.972,.96,.945,.94][n]
    drift=[-3,5,-41,-34,32,64,37,4][n]
    depth=[5.6,10.,17.,46.,26.,23.,14.,9.][n]
    jitter=rng.standard_normal((H,1),dtype='float32')*depth*.64
    y=(Y-540-vertical)*(scale-bow*((X-960)/960)**2)+540
    x=X+jitter-drift
    a=remap(a,x,y,cv.BORDER_REFLECT)
    a=blur(a,depth,1.71)
    if n>=1:a[:,:655]=blend(a[:,:655],blur(a[:,:655],29,3.6),.87)
    if n<6:
        k=curve(f,(6878,.03),(6880,.14),(6882,.45),(6883,.0))
        white=cv.LUT(a[:,:,1],smooth((U-19)/182.))
        a=wash(a,(244,246,246),k*white)
    if n>=3:
        a=grain(a,f,6.0)
        a=cv.convertScaleAbs(a,alpha=.946)
    if n==5:
        light=ringing(np.zeros_like(a),6144)
        return cv.add(cv.convertScaleAbs(a,alpha=.931),blend(np.zeros_like(light),light,clip((185.-a[:,:,1])/198.)*.83+.111))
    level=[.015,.125,.21,.82,.97,.65,.86,.421][n]
    scan=np.maximum(0,np.sin(y*(np.pi/16.8)))**9*level
    return cv.add(a,cv.cvtColor(to8(scan*56),cv.COLOR_GRAY2BGR))

def cells(a,f):
    # A second low-frequency modulation gives the microscopic plane a softer
    # fall-off. Keep the pointer and the calibration strip on their own focus.
    left=a[157:913,435:1492]
    b=blur(left,4.25)
    if f<6905 or f>6960:b=blur(b,2.26)
    # Improve contrast at the edges of the developing negative.
    high=curve(f,(6886,1.04),(6896,1.21),(6928,1.22),(6934,1.13),(6951,1.08),(6975,1.11),(7016,1.09))
    b=cv.LUT(b,to8(np.interp(U,[0,30,61,117,166,190,225,255],[0,24,56,123,175,194,216,255])))
    unsharp=cv.addWeighted(b,high,blur(b,18.),1.-high,0)
    keep=mask(410,126,1123,848,71)[157:913,435:1492]
    keep*=1-.98*mask(492,788,829,109,22)[157:913,435:1492]
    keep*=1-.96*mask(951,525,741,69,18)[157:913,435:1492]
    keep*=1-.96*mask(0,504,600,178,34)[157:913,435:1492]
    left[:]=blend(left,unsharp,keep)
    a=blur(a,.488)
    if f<=6888:
        a=blur(a,[12.8,6.1,2.7][f-6886],1.46)
        if f==6886:
            b=ringing(np.zeros_like(a),6148)
            a=cv.add(a,np.roll(b,167,axis=0))
    return gate(grain(a,f,1.875),162,917)
