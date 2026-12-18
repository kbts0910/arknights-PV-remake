"""Independent upper-right ink in the coat shot.
Run python -m coat.wash in S01. The exported washes are blue-grey ink on alpha,
not RGB cut-outs. Hair and wind exposures have independent mattes and transforms.
"""
from pathlib import Path
import cv2 as cv
import numpy as np

ROOT=Path(__file__).resolve().parent
STORE=ROOT/'wash'
PAPER=ROOT/'separate'/'wash_paper.png'
START=1060
WIDTH=1920-START
HEIGHT=560
# Left edges of the sky study, in local coordinates, sampled every 50px.
# The first three exposures avoid the translucent buckle. Later ones explicitly
# cut back around overhanging locks and transient brush fans.
WINDOW={
 446:[215,276,288,305,328,345,345,346,360],
 449:[427,423,419,437,468,482,508,509,507],
 452:[170,226,298,317,336,336,343,347,364],
 456:[3,12,72,161,195,233,269,283,282],
 459:[10,19,28,55,112,147,196,237,267],
 462:[0,0,19,67,102,149,190,223,241],
 465:[0,18,54,91,124,160,198,213,212],
 468:[0,28,67,115,153,180,199,202,185],
 471:[83,121,141,163,186,203,205,188,176],
 474:[0,3,39,102,171,218,252,270,302],
 477:[0,4,45,99,176,235,275,277,264],
 481:[55,55,34,71,136,219,274,295,294],
 484:[94,111,127,242,287,305,298,264,241],
 487:[0,20,64,99,132,171,206,224,238],
 490:[0,16,65,111,171,178,192,223,315],
 493:[0,63,175,198,199,212,228,231,209],
 496:[0,6,31,86,153,207,246,263,264],
 499:[0,27,133,171,216,231,240,269,268],
 502:[0,12,162,194,219,220,221,239,245],
 506:[71,84,104,128,148,176,196,211,201],
 509:[44,58,84,126,156,180,186,197,195],
 512:[34,59,145,180,204,231,248,241,240],
 515:[27,60,108,146,175,212,245,261,269],
 518:[14,46,104,189,252,289,302,299,271],
 521:[45,71,73,102,166,221,270,280,286],
 524:[0,28,217,274,282,283,282,283,279],
 527:[0,14,66,117,166,188,204,211,210],
 531:[0,25,66,116,155,189,205,206,221],
 534:[16,44,92,118,172,209,233,247,246],
 537:[0,22,52,108,165,219,242,248,260],
 540:[0,16,62,127,194,224,249,263,262],
 543:[16,58,116,182,246,291,302,292,274],
 546:[0,24,67,118,158,191,201,223,229],
 549:[21,42,74,116,154,181,201,201,198],
 552:[0,54,179,202,216,224,217,217,211],
 556:[0,29,94,150,179,215,239,245,253],
 559:[0,48,121,180,228,269,288,296,299],
 563:[0,63,119,187,244,272,305,312,300],
}
clip=lambda x:np.clip(x,0.,1.)
u8=lambda x:np.rint(np.clip(x,0.,255.)).astype(np.uint8)
def field(rng,shape,size,kind=cv.INTER_CUBIC):
    h,w=shape
    return cv.resize(rng.standard_normal((max(2,h//size),max(2,w//size)),dtype='float32'),(w,h),interpolation=kind)
def smooth(a):
    a=clip(a)
    return a*a*(3.-2*a)

def make_paper():
    """A replacement for the duplicated sky strips only. Surface stays in world space."""
    base=cv.imread(str(ROOT/'separate'/'paper.png'),cv.IMREAD_COLOR)
    if base is None:raise FileNotFoundError(ROOT/'separate'/'paper.png')
    rng=np.random.default_rng(7431)
    h,w=base.shape[:2]
    y,x=np.indices((h,w),dtype=np.float32)
    grain=field(rng,(h,w),1)
    broad=field(rng,(h,w),97)
    coarse=field(rng,(h,w),13)
    fine=field(rng,(h,w),3)
    threads=cv.GaussianBlur(grain,(17,3),4.8,sigmaY=.61)
    # Keep the far ground slightly darker. Fibres and local roughness are held
    # on the sky track and never sampled from the animated character.
    level=226.-3.9*smooth((y-162.)/351.)+broad*.81+coarse*.72+fine*1.38+grain*3.0+threads*4.0
    q=rng.random(level.shape)
    level-=clip((q-.9984)*1050)*rng.uniform(13,38,level.shape)
    level+=clip((.00075-q)*1640)*rng.uniform(6,20,level.shape)
    paper=np.dstack((level+.35,level,level-.04))
    feather=smooth((x-1090+13*broad+8*coarse)/140)[...,None]
    return u8(base*(1-feather)+paper*feather)

def build_overlay(n,frame):
    """Return a straight-alpha BGRA wash, placed at (1060,0) on a 1920x560 canvas.

    Pass one BGR source exposure, either 1920x560 or the 860x560 right area.
    This produces isolated pigment only. It has no embedded background.
    """
    n=int(n)
    if frame.shape[:2]==(1080,1920):frame=frame[256:816]
    if frame.shape[:2]==(560,1920):frame=frame[:,START:]
    if frame.shape[:2]!=(HEIGHT,WIDTH):raise ValueError(('Unexpected frame size',frame.shape))
    out=np.zeros((HEIGHT,WIDTH,4),np.uint8)
    if n<446 or n>=570:return out
    ref=max(t for t in WINDOW if t<=n)
    rng=np.random.default_rng(ref*979+391)
    h,w=378,WIDTH
    y,x=np.indices((h,w),dtype=np.float32)
    src=frame[:h,:,:3].astype(np.float32)
    grain=field(rng,(h,w),1)
    brush=field(rng,(h,w),3)
    fibre=field(rng,(h,w),11)
    tooth=field(rng,(h,w),29)
    # Measure local pressure in the green channel, retaining detached bristle
    # fragments and the wider curved ridge as two different spatial scales.
    L=src[:,:,1]
    paper=np.clip(cv.GaussianBlur(cv.dilate(L,np.ones((7,7),np.uint8)),(27,27),5.)-5.1,222.,228.)
    loss=np.maximum(0.,paper-L)
    broad=cv.GaussianBlur(loss,(11,11),2.35)
    shape=loss*.946+cv.GaussianBlur(loss,(3,3),.7)*.054
    sparse=smooth((shape-5.9)/7.6)
    wet=smooth((broad-5.3)/8.)
    charge=np.maximum((shape-1.9)*sparse,(broad-4.2)*wet*.39)
    # Repaint on a fresh fibre surface. A small independent deflection prevents
    # the pressure from carrying the source surface or codec grain through.
    tx=x+.116*fibre+.067*brush
    ty=y+.106*tooth+.058*grain
    relief=cv.remap(charge,tx,ty,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    relief=np.maximum(0.,relief*(1.029+.055*brush+.086*grain))
    # Reserve both shoulder and hair envelopes. A dark, contiguous strand never
    # belongs to this background. It is painted on the lock or wind track.
    border=np.interp(y,np.arange(0,401,50),WINDOW[ref])
    guard=smooth((x-border+2.8*fibre)/17.)
    if ref<456:
        # An isolated angle of colour remains in the exposed sky ABOVE the
        # translucent boot. Keep it clear of the crossing locks and buckles.
        top=np.interp(y,[0,45,75,117],{446:[40,57,89,141],449:[0,34,78,143],452:[15,32,73,127]}[ref])
        cap=smooth((x-top+3.1*brush)/22.)*smooth((104.-y+2.2*tooth)/36.)
        cap*=smooth((L-131.)/42.)
        guard=np.maximum(guard,cap)
    guard*=smooth((372.-y+2.6*tooth)/64.)
    guard*=smooth((857.-x+1.7*tooth)/19.)
    dense=cv.dilate((L<95).astype(np.float32),np.ones((7,7),np.uint8))
    guard*=1.-cv.GaussianBlur(dense,(7,7),1.6)*smooth((border+98.-x)/41.)
    guard*=1.-smooth((y-235)/47.)*smooth((x-721)/58.)
    if n>=560:
        guard*=np.interp(n,[560,562,565,570],[1.,.96,.65,0.])
    # Cold grey with a muted blue edge, derived only from averaged colour bias.
    blue=cv.GaussianBlur((src[:,:,0]-L),(21,21),5)
    tint=np.clip(blue*3.25+7.5,0.,36.)
    body=94.+6.*tooth+3.*grain+3.1*fibre
    density=clip(relief/(225.-body))*guard
    if n<456:density*=1.27
    elif n<465:density*=np.interp(n,[456,462,465],[1.24,1.14,1.])
    out[:h]=u8(np.dstack([body+tint,body,body-tint*.265,density*255]))
    out[out[:,:,3]<=1]=0
    return out

def build():
    from .shot import TIMES
    STORE.mkdir(exist_ok=True)
    assert cv.imwrite(str(PAPER),make_paper())
    cap=cv.VideoCapture(str(ROOT.parents[1]/'A Necessary Message.mp4'))
    cap.set(1,446)
    for n in range(446,500):
        assert cap.grab()
        if n not in TIMES:continue
        im=cap.retrieve()[1][256:816]
        m=build_overlay(n,im)
        assert cv.imwrite(str(STORE/f'wash_{n}.png'),m,[cv.IMWRITE_PNG_COMPRESSION,3])
        print(n,round(float(np.mean(m[:,:,3])),2),int(np.count_nonzero(m[:,:,3])),flush=True)
    cap.release()
if __name__=='__main__':
    cv.setNumThreads(3)
    build()
