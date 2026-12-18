"""A white lithographic edging, separate mirrored drawings over dark
and light parts. Store only pigment opacity. Local positions follow the
moving etched outline, independent of the dolly and the lens.
"""
from painter import *
WIDTH=218
HEIGHT=1080
SIZE=(WIDTH,HEIGHT)
SHAPE=(HEIGHT,WIDTH)
TICKS=[4127,4139,4142,4147,4151,4157,4162,4166,4173,4180,4188,4194,4199,4205,4209,
       4213,4218,4221,4227,4229,4230,4233,4244,4252,4257,4264,4269,4275,4279,4282,
       4290,4296,4300,4305,4309,4313,4316,4320,4324,4326]
def region(im,i):return im[:,:WIDTH].copy() if not i else im[:,::-1][:,:WIDTH].copy()
def width_x(i):return 0 if not i else 1920-WIDTH
def paint(ink):
    tiny=P(ink.min(2))
    green=P(ink[:,:,1])
    blue=P(ink[:,:,0])
    red=P(ink[:,:,2])
    k=c.getStructuringElement(c.MORPH_ELLIPSE,(21,21))
    low=c.morphologyEx(tiny,c.MORPH_OPEN,k)
    wall=blur(low,1.88)
    a=unit((tiny-wall)/np.maximum(12.,248.-wall))
    high=unit((green-blur(green,2.5))/np.maximum(11.,(252.-blur(green,2.5))*.78))
    purity=smooth((tiny-103.)/76.)*smooth((117.-abs(red-blue))/68.)
    f=unit((.91*a+.17*high)*purity)
    confidence=.13+.87*smooth((225.-wall)/63.)
    return f,confidence
def blend(gather):
    # The two sides share the outline but the camera throws different
    # parts of the print out of focus on each side.
    estimate=np.zeros(SHAPE,np.float32)
    weight=np.zeros_like(estimate)
    for a,w in gather:
        estimate+=np.minimum(.86,a)*w
        weight+=w
    estimate/=np.maximum(.35,weight)
    for step in range(2):
        total=np.zeros_like(estimate)
        weight.fill(0)
        for a,w in gather:
            den=(.084+np.abs(a-estimate))**.84
            m=w/den
            total+=a*m
            weight+=m
        estimate=total/np.maximum(.1,weight)
    return estimate
def gather():
    samples=[[],[]]
    for n,pic in grab(TICKS,crop=False):
        for i in (0,1):
            alpha,quality=paint(region(pic,i))
            if n>=4229 and not i:quality[769:,85:]*=.05
            if 4231<=n<=4281 and i:quality[462:624,68:]*=.1
            if n<4229 and n>4130:
                quality[:272,124:]*=.19
                quality[808:,107:]*=.26
            samples[i].append((alpha,quality))
    raw=[blend(rows) for rows in samples]
    for i,alpha in enumerate(raw):
        save(MATS/f'fire{i}.png',u8(255*alpha))
        print('stencil',i,round(float(alpha.mean()),4),flush=True)
def stencils():
    raw=[P(read(MATS/f'fire{i}.png'))/255. for i in (0,1)]
    out=[]
    for i,pic in enumerate(raw):
        shape=.62*pic+.38*raw[1-i]
        shape=unit((shape-.009)/.884)
        comps,labels,stats,_=c.connectedComponentsWithStats(np.uint8(blur(shape,2.4)>.083))
        accept=np.float32([j>0 and stat[-1]>65 for j,stat in enumerate(stats)])
        support=blur(spread(accept[labels],3),1.9)
        shape=unit(shape+.48*(shape-blur(shape,1.8)))
        out.append(shape*support)
    return out
if __name__=='__main__':gather()
