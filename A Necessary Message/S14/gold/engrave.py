"""Subpixel letterpress registration. The printed letters are refracted too.
Use a separate lens for the type to avoid welding a serif to the blade."""
from process import *
PRINT=(1368,173)
LOD=(61,9)
def backing(n,camera):
    m=P(camera['uv'])
    xy=(grid(*SHAPE)+zoom(m,SHAPE))[TEXT]+P([0.,top(n)])
    base=c.remap(artwork(),xy,None,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
    b=unit(zoom(P(camera['soft']),SHAPE)[TEXT])
    light=zoom(P(camera['shade']),SHAPE)[TEXT]
    return np.clip(P(c.blendLinear(blur(base,5.93),base,b,1.-b))+light,1.,253.)
def fit_alpha(q,bg,ink):
    tint=ink-bg
    power=(tint*tint).sum(2)
    amount=unit(((q-bg)*tint).sum(2)/np.maximum(power,144.))
    err=np.linalg.norm(q-bg-tint*amount[:,:,None],axis=2)
    valid=power/(power+1403.)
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
    ink=P([71.,103.,236.] if red(n) else [247.,249.,250.])
    signal,weight,valid=fit_alpha(q,bg,ink)
    mesh,dry=lens_of_type(ref,signal,valid)
    # Fit a diffuse copy in addition to the sharp stroke.
    wet=blur(dry,5.29)
    d=wet-dry
    r=signal-dry
    support=spread(dry,2)
    w=valid*unit(support*12.)
    dims=(137,17)
    blur_amount=blur(subsample(r*d*w,dims),.46)/(blur(subsample(d*d*w,dims),.46)+.00045)
    blur_amount=smooth((blur_amount-.045)/.88)
    diffuse=unit(zoom(blur_amount,PRINT))
    mixed=unit(dry+d*diffuse)
    # Contrasty exposures can recover the finer grain under a thin stroke.
    contact=smooth(spread(dry,2)*24.)*.96+.04
    contact+=unit(wet*8.)*diffuse*(1.-contact)
    cap=unit(mixed*28.+spread(dry,1)*8.+.14)*contact
    selected=cap*valid**.56
    observed=unit(signal-.008)
    result=unit(mixed+(observed-mixed)*selected)
    # Isolated pixels far from the printed letter vanish.
    result*=unit(spread(dry,5)*24.+wet*54.0)
    return ink,result,mesh,blur_amount
def run_letter(ids):
    stats=[]
    saved=[]
    raw={}
    t0=time.monotonic()
    for i,(n,im) in enumerate(shots(ids)):
        with sample(n) as camera:
            q=P(im[TEXT])
            bg=backing(n,camera)
            old=P(camera['letters'])/255.
            key,alpha,mesh,defocus=print_measured(q,bg,n,letter(title(n)))
            ref=u8(bg+(key-bg)*old[:,:,None])
            new=u8(bg+(key-bg)*alpha[:,:,None])
            d1=abs(ref-q);d2=abs(new-q)
            stats.append([n,d1.mean(),d2.mean(),np.percentile(d1,98),np.percentile(d2,98),np.percentile(abs(mesh),95)])
            raw[str(n)]=dict(stamp=u8(alpha*255.),mesh=mesh.astype('float16'),defocus=u8(defocus*255.),ink=key)
            if n in [5114,5132,5158,5179,5207,5231,5263,5295]:
                v=np.vstack([u8(q),ref,new,u8((P(q)-P(new))*2.+127.)])
                save(STUDY/f'press_proof_{n}.jpg',v)
                saved.append(n)
            if i%9==0 or n in saved:print(n,np.round(stats[-1][1:],3),'s',round(time.monotonic()-t0,1),flush=True)
            if len(ids)>8:
                p=TRACK/'type'
                p.mkdir(exist_ok=True)
                np.savez_compressed(p/f'{n}.npz',**raw.pop(str(n)))
    print('Average',np.array(stats).mean(0),flush=True)
    if len(ids)>8:np.savetxt(TRACK/'ink_compare.csv',stats,fmt='%.6f',delimiter=',',header='frame,before,after,p98old,p98new,displacement')
if __name__=='__main__':run_letter(list(map(int,sys.argv[1:])) if len(sys.argv)>1 else distinct())
