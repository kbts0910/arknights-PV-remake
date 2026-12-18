"""Rigid gate, eye-level refraction and travelling focus for F5300–5374.
Estimate local tangent displacement from visible brush ridges and clamp
ill-conditioned measurements on the saturated side of the hair."""
from panel import *
from thermal import heat,bend
from lens import estimate_fog
import time
OUT=C/'lens';OUT.mkdir(exist_ok=True)
@lru_cache(1)
def original():return read(M/'portrait.png')
@lru_cache(1)
def mask():
    s=sample_press()
    allow=1.-spread(P(s>.044),5)
    allow[:3]=0.;allow[-4:]=0.
    return allow
def shift(n,art,frame):
    p=heat(5200,art,frame,mask())
    # The hottest source passes outside the right eye, never drag the hair
    # to follow it. Retain the small-scale flex in the lower locks.
    yy,xx=np.indices(p.shape[:2],np.float32)
    end=smooth((n-5327)/27.)
    right=smooth((xx-84.)/19.)*end
    mid=np.median(p[7:30,6:78],axis=(0,1))
    ease=np.clip(.10+right*.45,0.,1.)
    p=p*(1.-ease[:,:,None])+blur(p,1.37)*ease[:,:,None]
    p=p+(mid-p)*right[:,:,None]*.19
    return P(p)
def focus(n,art,frame):
    # The opening blur sweeps across the eyelid in six exposures. Its depth
    # and softness are measured apart from the background lens.
    j=estimate_fog(art,frame,mask())
    y,x=np.indices(j.shape,np.float32)
    j*=1.-.57*smooth((x-160.)/54.)*smooth((n-5331.)/24.)
    j*=1.-.78*smooth((n-5350.)/24.)*smooth((x-103.)/39.)
    m=np.zeros_like(j)
    if n<=5309:
        # A larger circle of confusion lies in front of the right iris.
        a=P(gray(art));b=P(gray(frame));x=blur(a,13.)-a
        y=b-a-blur(b-a,22.)
        w=mask()/(1.+np.square(y/74.))
        v=blur(small(x*y*w,(240,70)),.78)
        den=blur(small(x*x*w,(240,70)),.78)
        strength=unit(v/(den+19.))
        shape=smooth((strength-.10)/.75)
        cx=np.arange(240)[None,:];cy=np.arange(70)[:,None]
        m=shape*P(smooth((cx-81.)/15.)*smooth((158.-cx)/12.)*smooth((cy-7.)/4.)*smooth((53.-cy)/9.))
        m=blur(m,.73)*smooth((5310.-n)/4.)
        j*=unit(1.-m)
    return P(j),P(m)
def illuminate(old,source,allow,size=(96,28)):
    # Exposure, prior to separate bokeh control. Keep only local moments
    # of pigment and atmosphere. These serve as a starting point to the fit.
    q=P(source)
    base=P(old)
    d=q-base
    avg=blur(small(allow,size),.8)
    t=blur(small(allow[:,:,None]*d,size),.8)/np.maximum(avg[:,:,None],.042)
    w=allow/(1.+np.square(np.max(np.abs(d-zoom(t,D)),axis=2)/20.))
    x=blur(small(w,size),.69)
    return blur(small(w[:,:,None]*d,size),.69)/np.maximum(.08,x[:,:,None])
def glass(art,uv,soft,eye):
    sharp=bend(art,uv)
    a=unit(zoom(soft,D))
    plate=c.blendLinear(blur(sharp,5.7),sharp,a,1.-a)
    if eye.max()>.002:
        m=unit(zoom(eye,D))
        plate=c.blendLinear(blur(sharp,13.1),plate,m,1.-m)
    return plate
def bars(n,img):
    # Thin strips around the lens. After the secondary cut at F5318 only
    # the first six rows at the top and the last two at the bottom change.
    if n<5318:
        shapes=[(130,262),(818,950)]
    else:shapes=[(254,262),(816,818)]
    strips=[c.resize(img[a:b],(136,b-a),interpolation=c.INTER_AREA) for a,b in shapes]
    return strips
def run(ids):
    art=original()
    t=time.monotonic()
    roll=[]
    for i,(n,img) in enumerate(grab(ids,False)):
        q=img[FRAME]
        u=shift(n,art,q)
        raw=bend(art,u)
        j,eye=focus(n,raw,q)
        plate=glass(art,u,j,eye)
        grade=illuminate(plate,q,mask())
        top,bottom=bars(n,img)
        np.savez_compressed(OUT/(str(n)+'.npz'),uv=u.astype('float16'),soft=u8(j*255.),eye=u8(eye*255.),grade=grade.astype('float16'),top=top,bottom=bottom)
        if n%4==0 or n in (5301,5303,5305,5374):
            current=u8(P(plate)+zoom(grade,D))
            d=c.absdiff(q,current)
            step=float((P(gray(d))*mask()).sum()/mask().sum())
            print(n,round(step,2),'shift',np.percentile(abs(u),[50,95]).round(2),'blur',np.array([j.mean(),eye.max()]).round(3),round(time.monotonic()-t,2),flush=True)
            if n in (5300,5301,5303,5305,5308,5312,5324,5332,5344,5356,5374):
                save(F/f'glass_{n}.jpg',np.vstack([q,current,u8(85.+(P(q)-P(current))*2.2)]))
                roll.append(np.hstack([q[90:303,993:1270],current[90:303,993:1270]]))
    if len(roll)>0:save(F/'left_eye.jpg',np.vstack(roll))
if __name__=='__main__':run(list(map(int,sys.argv[1:])) if len(sys.argv)>1 else seq())
