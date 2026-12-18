"""Display sync, scan-line bleed, defocused meter and monitor reversal."""
from lens import *

# The two failed scans reprise the same oscillation, shifted by one beat.
EXPOSURE=[
 (0,1.2,4,1,10,(232,229,231)),(28,9,-17,34,18,(225,218,221)),
 (56,22,46,21,15,(228,222,226)),(-44,20,39,7,13,(230,228,231)),
 (20,12,63,1,10,(234,233,235)),(29,10,58,23,8,(237,237,240)),
 (40,7,-16,.8,5,(236,239,241)),(36,5,-7,.4,4,(236,239,241)),
 (-16,5,4,1.5,11,(231,229,231)),(0,6,2,1.5,18,(225,218,221)),
 (28,8,-14,32,14,(229,225,226)),(56,22,49,18,13,(231,228,230)),
 (-44,23,40,6,11,(234,234,237)),(20,12,63,1,8,(236,237,240)),
 (31,9,52,21,6,(236,237,240)),(40,7,-16,.8,4,(236,238,240)),
 (36,5,-9,.36,10,(230,229,231)),(-16,6,3,.74,19,(224,217,220)),
 (0,9,-4,2,15,(228,224,226)),(0,12,-2,4,3,(247,247,247)),
 (28,9,0,18,2,(245,246,247)),(34,12,0,21,2,(240,240,242)),
 (-24,18,0,32,2,(239,240,241))]
@lru_cache(maxsize=1)
def shoulders():
    return smooth((np.abs(X-960)-390)/493)
def sync_loss(a,f):
    if f<6117:
        if f>=6105:
            a=cv.add(a,cv.cvtColor(np.broadcast_to(to8(shoulders()*curve(f,(6105,0),(6116,14))),(H,W)),cv.COLOR_GRAY2BGR))
        return a
    v,sigma,fringe,streak,scan,target=EXPOSURE[f-6117]
    rng=np.random.default_rng(f)
    b=blur(a,sigma)
    if f in (6119,6120,6121,6128,6129,6130):
        b=blend(b,blur(b,60,3),.61)
    # High-amplitude sync loss is strongest over the high-contrast marks.
    for box in (np.s_[50:315,:697],np.s_[871:1045,1310:]):
        m=a[box]
        e=rgb(blur(m,streak,1.7),-fringe,0)
        e=blend(e,blur(e,46,2),.41 if abs(fringe)>15 else .1)
        b[box]=blend(e,blur(m,streak,.72),.61 if abs(fringe)<22 else .43)
    b[319:810,390:1540]=blend(b[319:810,390:1540],blur(b[319:810,390:1540],21),.41)
    jitter=clip((sigma-3)/12)
    d=(rng.standard_normal((H,1),dtype=np.float32)*3.5+np.sin(Y*.101+f)*2.5)*jitter
    b=remap(b,X+d,Y-v)
    b=blend(b,rgb(b,fringe*.64,0),.201)
    if f>=6136:
        b=cv.addWeighted(b,[.64,.7,.63,.49][f-6136],np.full_like(b,245),[.36,.3,.37,.51][f-6136],0)
    # A rolling five-pixel scan. Scan amplitude and phase are independent.
    bands=[(15.3,-3.13),(30.5,-1.85),(22,-.42),(15.4,-3),(8.3,-3.05),(3,-3.06),(0,0),(0,0),(15.8,-1.28),(30.5,3.12),(23,-1.88),(14.4,-.44),(2.2,-3.07),(1.5,-3.08),(1.3,-3.08),(1.2,-3.07),(13.7,-.49),(25,-1.15),(24.3,3.04)]
    amplitude,phase=bands[f-6117] if f<=6135 else (0,0)
    beam=np.cos(Y*(2*np.pi/5)+phase)*amplitude
    noise=rng.standard_normal((H,W),dtype=np.float32)*curve(f,(6117,1.5),(6120,6.2),(6126,1),(6130,6.1),(6135,1.2),(6139,7.62))
    edge=shoulders()*curve(f,(6117,13),(6123,21),(6126,15),(6130,18),(6135,12),(6136,10),(6139,14))
    result=b.astype('float32')
    shift=np.array(target,dtype='float32')-np.array(cv.mean(b)[:3],dtype='float32')
    result+=shift
    result+=(beam+noise+edge-edge.mean())[:,:,None]
    return to8(result)

def ringing(a,f):
    # Vertical lock failure: bright phosphor patches extend along the scan,
    # above a slightly bowed double rack of lines. Subtitles are downstream.
    if f<=6142:return a*0
    if f>6152:return a
    n=f-6143
    rng=np.random.default_rng(f)
    weights=[1.,.91,.71,.36,.075,.018,.0,.0,.0,.0]
    noise=weights[n]
    gamma=[.04,.23,.42,.72,.96,1.,1.,1.,1.,1.][n]
    jitter=rng.standard_normal((H,1),dtype=np.float32)*[25,21,15,13,9,6,5,4,2.7,.7][n]
    # A deflected line also carries the top-left type.
    b=remap(a,X+jitter,Y-[0,14,35,28,11,-16,-16,4,0,0][n])
    b=blur(b,[39,33,19,15,11,9,8,4,3,1.2][n],.91)
    b=cv.convertScaleAbs(b,alpha=gamma)
    if f>6149:return b
    q=(X-960)/960
    v=Y+(Y-540)*(.049 if n>0 else .021)*q*q
    freq=2*np.pi/(24.66 if n==0 else 51.1)
    lines=(np.maximum(0.,np.cos(v*freq+n*1.18))**8+.58*np.maximum(0.,np.cos(v*freq+n*1.18+1.86))**13)
    field=(54*lines+7.6+rng.normal(0,4.15,(H,1)).astype('float32'))*noise
    if n<2:
        # Vertical strip shutters have different lengths at each loss of sync.
        hot=np.zeros_like(field)
        for x,y,w,h,gain in [(426,49,210,119,.87),(948,135,170,146,1),(1066,14,98,54,.43),
                              (164,518,129,160,.45),(891,551,82,110,.28),
                              (1347,603,165,112,.98),(1351,803,164,112,.87),(1350,1016,143,96,.81),
                              (1902,994,61,128,.76)]:
            if not n and y>550:continue
            x=x+(69*n if y==135 else 0)
            pen=np.maximum(0,1-abs(Y-y)/h)
            stamp=smooth(pen*8)*np.exp(-((X-x)/(w*(.46 if n else .58)))**2)
            hot+=stamp*gain*(174 if not n and 160<y<600 else 248)
        field+=remap(hot,X+jitter*.45,Y)
    # The return signal shears across the right-hand edge while the type
    # moves back to the left corner.
    if n<=5:
        tag=read('os',6200)[109:222,40:354,3]
        ghost=cv.resize(tag,(522,142),interpolation=cv.INTER_LINEAR)
        ghost=blur(ghost,33 if n<5 else 29,.72)
        y=[150,192,213,207,214,495][n];x=[1241,1278,1276,1300,1285,1264][n]
        field[y:y+142,x:x+522]+=ghost*[.66,.8,.91,.96,.82,.8][n]
    return cv.add(b,cv.cvtColor(to8(field),cv.COLOR_GRAY2BGR))

REVERSALS={first+i:u for first,n in [(6162,7),(6207,3),(6262,7),(6328,3)]
           for i,u in enumerate([255,39,173,12,255,119,255][:n])}
DIMMER={6377+i:u for i,u in enumerate([.19,.745,.063,1.,.51,1.,0.,1.,0.,1.,0.,1.])}
DIMMER.update({6624+i:u/255 for i,u in enumerate([255,245,232,223,216,209,197,186,152,117,64,10])})

def screen(a,f):
    if f<6153:return ringing(a,f)
    if f>=7828:return blur(a,.69)
    if f>=7663:
        a=look(a,[0,4,8,33,84,142,199,255],[0,0,5,27,74,129,190,255])
        return blur(a,.427)
    if f<6388:
        cv.LUT(a,to8(255*(U/255)**1.31),dst=a)
        if 6248<=f<=6279:
            sigma=curve(f,(6248,0),(6253,1.1),(6260,4.75),(6266,10.5),(6271,8.1),(6276,3.2),(6279,.6))
            mid=a[154:909,544:1376]
            mid[:]=blur(mid,sigma)
    else:
        body=a[406:712,0:1506]
        body[:]=cv.LUT(body,to8(255*(U/255)**1.22))
        focus(a,1270,771,720,220,4.2,82,.7)
    a=blur(a,.398)
    if f in REVERSALS:a=blend(a,255-a,REVERSALS[f]/255.)
    if f in DIMMER:a=cv.convertScaleAbs(a,alpha=DIMMER[f])
    return a
