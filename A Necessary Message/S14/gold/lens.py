"""Measure a continuous plate of hot glass. The inputs to the player are
a displacement field, defocus nodes and a lighting table, not film frames."""
from register import *
from functools import lru_cache
CAL=TRACK/'lens'
CAL.mkdir(exist_ok=True)
SHAPE=(WIDTH,HEIGHT)
FOCUS=(240,70)
GRADE=(150,44)
@lru_cache(3)
def letter(label):
    x=read(MATS/(label.upper()+'.png')).astype('float32')*(1./255.)
    if label in ('hold','peace'):
        # These two dates share the small flanking inscription.
        y=read(MATS/('PEACE.png' if label=='hold' else 'HOLD.png')).astype('float32')*(1./255.)
        for lo,hi in [(0,329),(972,x.shape[1])]:
            a=x[:,lo:hi];a[:]=.46*a+.54*np.maximum(a,y[:,lo:hi])
    return x
def letter_mask(n):
    mask=np.ones((HEIGHT,WIDTH),np.float32)
    alpha=letter(title(n))
    mask[TEXT]=1.-spread(smooth(alpha*11.),5)
    return mask
def diffuse(d,weight,sz,sigma=.62):
    norm=blur(subsample(weight,sz),sigma)
    a=blur(subsample(d*weight,sz),sigma)/(norm+.0001)
    return a
def estimate_fog(bg,f,excl):
    # Optical spatial frequencies above the ink scale. Estimate scattering
    # from losses of local contrast and interpolate in low-contrast paper.
    a=P(grey(bg));b=P(grey(f))
    low=blur(a,6.1)
    x=low-a
    y=b-a-blur(b-a,9.)
    t=0.
    for k in range(2):
        w=excl/(1.+((y-t)/32.)**2)
        high=blur(subsample(x*y*w,FOCUS),.61)
        density=blur(subsample(x*x*w,FOCUS),.61)
        focus=unit((high-2.)/(density+16.))
        t=zoom(focus,SHAPE)*x
    # Release a small amount of blur to retain the high-contrast brush.
    focus=smooth((focus-.11)/.86)*.99
    return focus
def foggy(pic,a):
    q=blur(pic,5.93)
    w=unit(zoom(a,SHAPE))
    return c.blendLinear(q,pic,w,1.-w)
def illuminate(bg,q,excl):
    # A multiplicative exposure and chromatic veil. Derive them from
    # coarse cells with red letters, white print and plate edges excluded.
    src=P(bg)
    dst=P(q)
    d=dst-src
    l=smooth_map(d,excl,GRADE,.83)
    for _ in range(2):
        prediction=zoom(l,SHAPE)
        error=np.max(np.abs(d-prediction),axis=2)
        w=excl/(1.+np.square(error/14.))
        w*=1.-.77*smooth((np.max(np.abs(src-blur(src,2.2)),axis=2)-12.)/18.)
        m=blur(subsample(w,GRADE),.62)
        look=blur(subsample((d-prediction)*w[:,:,None],GRADE),.62)
        l+=.84*look/np.maximum(.25,m[:,:,None])
    return l
def measure(n,q):
    panel=artwork()
    a=view(panel,n)
    allow=letter_mask(n)
    m=heat(n,a,q,allow)
    b=bend(a,m)
    spreadmap=estimate_fog(b,q,allow)
    out=foggy(b,spreadmap)
    light=illuminate(out,q,allow)
    return m,spreadmap,light,out
@lru_cache(1)
def artwork():return read(MATS/'painting.png')
def warp_panel(n,v,m):
    # Apply pan and refractive displacement in one sampling operation.
    xy=grid(*SHAPE)+zoom(m,SHAPE)+P([0.,top(n)])
    return c.remap(v,xy,None,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
def closeup(out,light):
    return u8(P(out)+zoom(light,SHAPE))
def print_key(out,q,n):
    c0=P([71.,104.,235.] if red(n) else [248.,249.,250.])
    a=P(out[TEXT]);ref=P(q[TEXT])
    shade=letter(title(n))
    # Estimate the local degree of defocus with constant colour and shape.
    # A fixed glyph can lose a serif but cannot drift across the page.
    d=c0-a
    power=(d*d).sum(2)
    relative=unit(((ref-a)*d).sum(2)/np.maximum(power,92.))
    l=blur(shade,5.2)
    e=l-shade
    defocus=relative-shade
    chance=power/(power+992.)
    w=unit((spread(shade,2)-.014)*10.)*chance
    scale=(138,18)
    t0=blur(subsample(w*defocus*e,scale),.45)
    t1=blur(subsample(w*e*e,scale),.45)
    acc=unit(t0/(t1+.001))
    soft=smooth((acc-.042)/.86)
    local=unit(zoom(soft,(shade.shape[1],shade.shape[0])))
    alpha=shade+local*e
    # Bring back the very fine transitions. Keep the topology constraint.
    prob=spread(smooth(shade*17.),1)
    near=unit((relative-alpha+.5))-.5
    hi=np.max(abs(d),2)
    extra=prob*chance*smooth((hi-21.)/62.)
    alpha=unit(alpha+near*extra*.88)
    return c0,alpha,soft
def run(ns):
    last=[]
    for i,(n,f) in enumerate(whole(ns)):
        q=crop(f)
        m,soft,light,out=measure(n,q)
        wash=closeup(out,light)
        ink,a,key=print_key(wash,q,n)
        upper,lower=rim(f,n)
        np.savez_compressed(CAL/f'{n}.npz',uv=m.astype('float16'),soft=soft.astype('float16'),shade=light.astype('float16'),letters=u8(a*255.),colour=ink,inkfocus=key.astype('float16'),upper=upper,lower=lower)
        if i%7==0 or n in [5114,5119,5141,5158,5160,5198,5208,5230,5241,5280,5294,5296]:
            art=wash.copy();art[TEXT]=u8(P(wash[TEXT])*(1.-a[:,:,None])+ink*a[:,:,None])
            err=c.absdiff(art,q)
            print(n,'err',np.round([err.mean(),err[TEXT].mean(),np.percentile(err,98),soft.mean(),key.mean()],3),flush=True)
            save(STUDY/f'press_{n}.jpg',np.vstack([q,art,u8(76.+(P(q)-P(art))*2.9)]))
if __name__=='__main__':
    ns=list(map(int,sys.argv[1:])) if len(sys.argv)>1 else distinct()
    run(ns)
