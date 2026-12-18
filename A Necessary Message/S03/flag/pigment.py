"""Reconstruct the threshold animation in the sky from a low-res time field.

Each 8x8 measurement votes only for a change of state from dark to red.
The script stores those times as an editable table. The final animation
uses a stationary paper texture and a moving dry brush on top.
"""
from board import *

def arrival(timing):
    w,h=240,102
    prior=c.resize(timing,(w,h),interpolation=c.INTER_CUBIC)
    key=np.arange(1297,1307,dtype='float32')[:,None,None]
    cost=(key-prior[None])**2*.108
    for n,f in grab(range(1297,1306),crop=False):
        im=f[132:948]
        b,g,r=c.split(im.astype(np.float32))
        # Ignore the silver snow, type, bright shaft and folded cloth.
        hot=smooth((8.-np.maximum(g,b))/5.)*smooth((14.-np.abs(r-44.))/9.)
        cold=smooth((26.-np.maximum(r,g))/9.)*smooth((b-r+.5)/3.)
        hot=c.resize(hot,(w,h),interpolation=c.INTER_AREA)
        cold=c.resize(cold,(w,h),interpolation=c.INTER_AREA)
        cost+=np.where(key<=n,cold[None],hot[None])
    z=np.argmin(cost,axis=0)
    table=z.astype('float32')+1297.
    # Thin ridges advance quickly. Dense sections get an extra fraction
    # of a frame before the red passes through the paper.
    clipped=np.minimum(cost-cost.min(0,keepdims=True),1.2)
    mass=np.exp(-clipped*6.)
    t=(mass*key).sum(0)/mass.sum(0)
    time=blur(table*.79+t*.21,.61)
    time=np.clip(time,1297.15,1305.)
    (BASE/'study').mkdir(exist_ok=True)
    np.savetxt(BASE/'study'/'arrival.csv',time,fmt='%.3f',delimiter=',')
    return time

def pigment(p,timing,shape):
    table=arrival(timing)
    h,w=shape
    q=c.resize(table,(w,h),interpolation=c.INTER_CUBIC)
    y,x=np.indices(shape,np.float32)
    ridge=field(753,shape,21,4)
    ridge=c.remap(ridge,x*.97,y+x*.67,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
    tooth=field(918,shape,5)*.117+field(822,shape,2)*.061+field(471,shape)*.064
    tooth+=ridge*.11
    veins=field(891,shape,4)
    q+=tooth+np.maximum(0.,veins-1.73)*.42
    for n in range(1297,1306):
        tint=field(953+n,shape,2)*.035
        pigment=smooth((n-q+.72+tint)/.43)
        if n==1305:pigment.fill(1.)
        mask=c.resize(pigment,(1920,816),interpolation=c.INTER_LINEAR)
        p.unique('red_bleed',9,n,encode(RED,mask))
