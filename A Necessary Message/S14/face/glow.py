"""Low frequency radiometry: the lens partly passes light from the
portrait, partly adds the six out-of-focus orbs and a short bloom below
the chin. Use local contrast, excluding the printed letters and the gate."""
from current import *
from sun import iris,sprite,LIGHTNAMES
V=(240,70)
BOOTH=C/'projection';BOOTH.mkdir(exist_ok=True)
LAMPS=M/'lamp';LAMPS.mkdir(exist_ok=True)
SAMPLE=(960,278)
def getcam(n):return np.load(OUT/f'{n}.npz')
def rebuild(cam):
    return glass(original(),P(cam['uv']),P(cam['soft'])/255.,P(cam['eye'])/255.)
def estimate(n,a,b):
    # Recover exposure from differences in the brightness of corresponding
    # groups of brushstrokes. Regularization is strongest in highlights.
    def rough(x):return small(x,SAMPLE)
    aa=rough(P(a));y=rough(P(b))
    support=rough(mask())[:,:,None]
    x=255.-aa
    d=y-aa
    def g(t,r=.78):return blur(small(t,V),r)
    # First, estimate a simple screen exposure in each color.
    w=support
    strength=g(x*x*w,.93)
    opening=unit(g(x*d*w,.93)/(strength+300.))
    h=unit(zoom(opening,SAMPLE))
    resid=d-x*h
    r=resid-zoom(g(resid*support,.75),SAMPLE)
    w=support/(1.+np.square(np.max(abs(r),axis=2,keepdims=True)/26.))
    # Estimate an affine model with slope regularized toward the simple
    # estimate. Direct and scattered light are controlled independently.
    density=g(w[:,:,0],.83)
    den=np.maximum(.001,density[:,:,None])
    def mean(z):return g(z*w,.83)/den
    center=mean(x);tint=mean(d)
    value=mean(x*x)-center*center
    mixed=mean(x*d)-center*tint
    eps=630.
    energy=unit((mixed+eps*opening)/(np.maximum(0.,value)+eps))
    energy*=smooth((n-5326.)/12.)*.95
    # With the shutter still closed to the moving flare, retain only
    # the steady fill. A small diffuse term avoids overfitting the edges.
    valid=smooth((density-.006)/.34)
    energy=energy*valid[:,:,None]+opening*(1.-valid[:,:,None])
    direct=tint-center*energy
    confidence=smooth((density-.014)/.24)
    safe=blur(direct*confidence[:,:,None],1.18)/np.maximum(.014,blur(confidence,1.18)[:,:,None])
    grade=direct*confidence[:,:,None]+safe*(1.-confidence[:,:,None])
    return unit(energy),np.clip(grade,-54.,85.)
def flood(art,beam,grade):
    h=unit(zoom(beam,D))
    t=zoom(grade,D)
    return P(art)*(1.-h)+255.*h+t
def save_thumbs():
    for k in LIGHTNAMES:
        ob=iris()[k]
        n,x,y,s,p,r=ob['keys'][0]
        board=np.zeros((H,W,3),np.uint8)
        draw(board,sprite(k),[x,y,s,p,r],origin=262)
        sample=small(board,V)
        save(LAMPS/f'{k}.png',sample)
def place():
    xyz=np.loadtxt(C/'orbits.csv',delimiter=',')
    rows=[]
    for i,row in enumerate(xyz):
        n=int(row[0])
        # Optical tracking is poor until the halo clears the top gate,
        # in that region continue the path of each light by hand.
        def on(dx,dy,t0,t1,k):
            a=smooth((n-t0)/(t1-t0))
            return [dx*(1.-a)+a*row[k],dy*(1.-a)+a*row[k+1]]
        x=np.interp(n,[5327,5346,5355,5364,5375],[-130.,-110.,-59.,-20.,0.])
        y=np.interp(n,[5327,5346,5355,5364,5375],[-148.,-122.,-95.,-34.,0.])
        rows.append([n,*on(x,y,5356,5367,1),*on(x*.85,y*.8,5348,5364,4),*on(-13.,-78.,5329,5335,7)])
    rows.append([5375,0.,0.,0.,0.,0.,0.])
    arc=np.array(rows)
    aa=arc[:,1:]
    aa[1:-1]=.24*aa[:-2]+.52*aa[1:-1]+.24*aa[2:]
    np.savetxt(C/'lights.csv',arc,fmt='%.3f',delimiter=',',header='frame,Crown_X,Crown_Y,Lower_X,Lower_Y,Right_X,Right_Y')
def project(ids):
    stats=[]
    t=time.monotonic()
    save_thumbs();place()
    strip=[]
    for i,(n,q) in enumerate(shots(ids)):
        with getcam(n) as camera:
            art=rebuild(camera)
            old=u8(P(art)+zoom(P(camera['grade']),D))
            energy,tone=estimate(n,art,q)
            np.savez_compressed(BOOTH/f'{n}.npz',beam=energy.astype('float16'),grade=tone.astype('float16'))
            new=u8(flood(art,energy,tone))
            def report(image):
                v=P(gray(c.absdiff(image,q)))
                weight=mask()
                return [float((v*weight).sum()/weight.sum()),float((v*weight)[:,1320:].sum()/weight[:,1320:].sum())]
            stats.append([n,*report(old),*report(new),energy.mean(),np.abs(tone).mean()])
            if n%5==0 or n>5372 or len(ids)<9:
                print(n,np.round(stats[-1][1:],3),round(time.monotonic()-t,1),flush=True)
            if n in (5300,5313,5330,5334,5338,5340,5344,5349,5354,5359,5362,5366,5369,5372,5374):
                strip.append(np.hstack([u8(energy*255.),u8(tone*4.+104.)]))
            if n in (5301,5338,5344,5356,5374):
                save(F/f'glow_{n}.jpg',np.vstack([q,new,u8((P(q)-P(new))*2.5+124.)]))
    if len(strip)>=12:
        save(F/'exposure.jpg',np.vstack([np.hstack(strip[i:i+3]) for i in range(0,len(strip),3)]))
    if len(ids)>24:
        np.savetxt(C/'gains.csv',stats,fmt='%.4f',delimiter=',',header='frame,maeBefore,rightBefore,maeAfter,rightAfter,light,grade')
if __name__=='__main__':project([int(n) for n in sys.argv[1:]] or seq())
