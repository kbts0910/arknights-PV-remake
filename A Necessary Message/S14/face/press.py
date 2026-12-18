"""Independent print displacement, bloom and visible alpha estimates for
TOMORROW'S SONG. The stamp remains above the hair and all optical lights."""
from glow import *
from emboss import painting_fields
PRINT=(1643,214)
LOD=(78,11)
subsample=small
SCRIBE=C/'press';SCRIBE.mkdir(exist_ok=True)
def fit_alpha(q,bg,ink):
    tint=ink-bg
    power=(tint*tint).sum(2)
    amount=unit(((q-bg)*tint).sum(2)/np.maximum(power,144.))
    err=np.linalg.norm(q-bg-tint*amount[:,:,None],axis=2)
    valid=power/(power+817.)
    confidence=valid/(1.+(err/21.5)**2)
    return amount,valid,confidence
@lru_cache(4)
def coord(w,h):return np.dstack(coords(h,w))
def lens_of_type(stamp,signal,valid,shape=LOD):
    mesh=np.zeros((shape[1],shape[0],2),'float32')
    board=coord(*PRINT)
    def measure(v,w):return blur(subsample(v*w,shape),.72)
    for s,its in ((1.63,3),(.72,3)):
        template=blur(stamp,s)
        line=blur(signal,s)
        x,y=slope(template)
        weights=blur(valid,1.34)
        channel=np.dstack([template,x,y])
        for j in range(its):
            z=interpolate(channel,board+zoom(mesh,PRINT))
            r=line-z[:,:,0]
            x,y=z[:,:,1],z[:,:,2]
            conf=weights/(1.+(r/.38)**2)
            aa=measure(x*x,conf);ab=measure(x*y,conf);bb=measure(y*y,conf)
            d=measure(x*r,conf);e=measure(y*r,conf)
            reg=.000029+.025*(aa+bb)
            h=aa+reg;k=bb+reg
            delta=h*k-ab*ab
            step=np.dstack([(k*d-ab*e)/delta,(h*e-ab*d)/delta])
            mesh+=np.clip(step,-1.25,1.25)*1.12
            mesh=.94*mesh+.06*blur(mesh,.91)
    mesh=np.clip(mesh,-5.7,5.7)
    full=interpolate(stamp,board+zoom(mesh,PRINT))
    return mesh,full
def print_measured(q,bg,n,ref):
    ink=P([248.,249.,250.])
    signal,weight,valid=fit_alpha(q,bg,ink)
    mesh,dry=lens_of_type(ref,signal,valid)
    # Fit a diffuse copy in addition to the sharp stroke.
    wet=blur(dry,5.29)
    d=wet-dry
    r=signal-dry
    support=spread(dry,2)
    w=valid*unit(support*12.)
    dims=(166,22)
    blur_amount=blur(subsample(r*d*w,dims),.46)/(blur(subsample(d*d*w,dims),.46)+.00045)
    blur_amount=smooth((blur_amount-.045)/.88)
    diffuse=unit(zoom(blur_amount,PRINT))
    mixed=unit(dry+d*diffuse)
    # Contrasty exposures can recover the finer grain under a thin stroke.
    contact=smooth(spread(dry,2)*24.)*.96+.04
    contact+=unit(wet*8.)*diffuse*(1.-contact)
    cap=unit(mixed*28.+spread(dry,1)*8.+.14)*contact
    # At a bright, narrow letter the hidden ink below is reconstructed
    # imperfectly. A local color residual should not suppress a visibly
    # neutral stroke. Constrain recovery to the two-pixel contour.
    neutral=unit((q.min(2)-151.)/76.)*unit((62.-(q.max(2)-q.min(2)))/41.)
    core=unit(spread(dry,2)*19.)
    feather=unit(blur(dry,3.4)*28.)*unit(diffuse*1.37)
    shape=unit(core+feather)
    low=unit((weight-.15)/.67)
    selected=np.maximum(cap*valid**.40,shape*low*.965)
    selected=np.maximum(selected,shape*neutral*.94)
    observed=unit(signal-.002)
    result=unit(mixed+(observed-mixed)*selected)
    # Isolated pixels far from the printed letter vanish.
    result*=unit(spread(dry,5)*24.+wet*54.0)
    return ink,result,mesh,blur_amount

def printed(base,stencil,ink):
    return base+(ink-base)*stencil[:,:,None]
def manual_press(n):
    with getcam(n) as camera:
        art,motion,beam,tint=painting_fields(n,camera)
        bg=flood(art,beam,tint)
    return np.clip(bg[BAND],0.,255.)
def inkproof(ids):
    stats=[]
    t=time.monotonic()
    imprint=sample_press()[BAND]
    for j,(n,shot) in enumerate(shots(ids)):
        q=P(shot[BAND])
        page=manual_press(n)
        ink,alpha,mesh,defocus=print_measured(q,page,n,imprint)
        old=printed(page,imprint,ink)
        new=printed(page,alpha,ink)
        a=abs(q-old);b=abs(q-new)
        stats.append([n,a.mean(),b.mean(),np.percentile(a,98),np.percentile(b,98),np.percentile(abs(mesh),95)])
        np.savez_compressed(SCRIBE/f'{n}.npz',stamp=u8(alpha*255.),ink=ink,mesh=mesh.astype('float16'),defocus=u8(defocus*255.))
        if j%5==0 or n in (5301,5313,5344,5374):
            print(n,np.round(stats[-1][1:],3),round(time.monotonic()-t,1),flush=True)
        if n in (5300,5301,5305,5313,5333,5344,5356,5371,5374):
            save(F/f'stamp_{n}.jpg',u8(np.vstack([q,new,u8((q-new)*2.2+120.),u8(alpha[:,:,None]*255.+np.zeros_like(q))])))
    print('Mean',np.mean(stats,axis=0),flush=True)
    if len(ids)>10:
        np.savetxt(C/'proof.csv',stats,fmt='%.6f',delimiter=',',header='frame,maeStatic,maeDynamic,p98Static,p98Dynamic,displacement')
if __name__=='__main__':inkproof([int(n) for n in sys.argv[1:]] or seq())
