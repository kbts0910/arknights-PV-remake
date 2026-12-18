"""Extract an independent stencil for each side.
The design scrolls slowly beneath a shifting defocus. A robust registered
atlas supports local warps through the pale paper and the orange title.
"""
from ornament import *
WIDTH=488
TOP=88
LENGTH=944
BOUNDS=(WIDTH,LENGTH)
SHAPE=(LENGTH,WIDTH)
SAMPLES=[3436,3440,3445,3450,3455,3461,3469,3473,3478,3484,3485,3489,
    3494,3498,3503,3507,3511,3515,3519,3521,3525,3530,3535,3541,3545,
    3548,3549,3555,3561,3571,3580,3586]
EXTRA_HOLDS=HOLDS+(3565,)
def tick(n):return n-sum(t<=n for t in EXTRA_HOLDS)
def movement(n):
    return (tick(n)-tick(3485))*.704
def camera(n):return mat(0,TOP-movement(n))
def refit(pic,n):
    return warp(pic,camera(n),BOUNDS)
def width_x(i):return 0 if i==0 else 1920-WIDTH
def paint(ink):
    tiny=P(ink.min(2))
    green=P(ink[:,:,1])
    blue=P(ink[:,:,0])
    red=P(ink[:,:,2])
    k=c.getStructuringElement(c.MORPH_ELLIPSE,(25,25))
    low=c.morphologyEx(tiny,c.MORPH_OPEN,k)
    wall=blur(low,2.05)
    a=unit((tiny-wall)/np.maximum(15.,247.-wall))
    # Preserve the inlaid dots inside the flame, even on cream paper.
    high=unit((green-blur(green,2.5))/np.maximum(11.,(252.-blur(green,2.5))*.78))
    purity=smooth((tiny-117.)/81.)*smooth((110.-abs(red-blue))/73.)
    f=unit((.87*a+.21*high)*purity)
    confidence=.35+.65*smooth((216.-wall)/63.)
    return f,confidence
def align(pic,ref):
    # Trace an ornament's inner and outer outlines together, independent
    # of the high-speed turn made by the underlying painted background.
    target=u8(blur(pic*250.,1.45))
    basis=u8(blur(ref*250.,1.45))
    flow=c.calcOpticalFlowFarneback(target,basis,None,.52,4,23,3,5,1.18,0)
    good=blur(np.minimum(pic,ref),4.)
    motion=blur(flow,3.8)
    # The local displacement follows the diagonal in each mirrored view.
    # Clamp any motion tending towards the unrelated lettering in the centre.
    q=np.linalg.norm(motion,axis=2)
    motion*=np.minimum(1.,15./np.maximum(q,.01))[:,:,None]
    return motion
def lookup(pic,flow):
    u,v=coords(*flow.shape[:2])
    return c.remap(pic,u+flow[:,:,0],v+flow[:,:,1],c.INTER_LINEAR)
def robust(images,confidence):
    g=np.zeros(SHAPE,np.float32)
    for x in images:g+=np.minimum(x,.76)
    g/=len(images)
    blend=np.zeros_like(g)
    sig=np.zeros_like(g)
    for a,h in zip(images,confidence):
        r=h/(.055+abs(a-g))**.54
        sig+=r
        blend+=a*r
    return blend/np.maximum(.013,sig)
def base_templates():
    fields=[[],[]]
    confidences=[[],[]]
    for n,f in grab(SAMPLES,crop=False):
        for i in (0,1):
            ink=region(f,i)
            a,weight=paint(ink)
            if n<3485:weight[356:449]*=.15
            if n<3485:weight[194:610]*=.72
            if n>=3549:weight[299:]*=.38
            if n>=3485 and i:weight[653:753,386:]=0.
            valid=refit(weight,n)
            fields[i].append(refit(a,n))
            confidences[i].append(valid)
        print('orient',n,round(movement(n),2),flush=True)
    for i in (0,1):
        images=fields[i]
        conf=confidences[i]
        ref=robust(images,conf)
        save(STUDY/f'lace_{i}_base.png',u8(255.*ref))
        adjusted=[]
        weights=[]
        for n,a,t in zip(SAMPLES,images,conf):
            inverse=align(ref,a)
            adjusted.append(lookup(a,inverse))
            weights.append(lookup(t,inverse))
        crisp=robust(adjusted,weights)
        sharp=unit(crisp+.59*(crisp-blur(crisp,1.4)))
        save(STUDY/f'lace_{i}_sharp.png',u8(255.*sharp))
        save(STUDY/f'lace_{i}_samples.jpg',u8(255.*np.hstack([adjusted[r] for r in (9,10,14,19)])))
        print('decor',i,flush=True)
if __name__=='__main__':base_templates()
