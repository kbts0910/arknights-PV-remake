"""Secondary exposure rig. Optical density adds for independent lights.
Seven editable apertures partition the radiance, so the same luminous
circles cross the cut into F5375 without following the head or type.
Calibrated only on a 240 x 70 lattice. Local shading is computed before
the flare to retain shadow detail even when the light is strong."""
from glow import *
NEAR=(960,278)
RAD=(480,139)
SKY=('Haze','Chin',*LIGHTNAMES)
@lru_cache(1)
def positions():
    values=np.loadtxt(C/'lights.csv',delimiter=',')
    return {int(a):P(b).reshape(3,2) for a,*b in values}
@lru_cache(1)
def emitters():
    return {name:P(read(LAMPS/f'{name}.png')).max(2)/255. for name in LIGHTNAMES}
@lru_cache(1)
def grid_low():
    xx,yy=coords(V[1],V[0])
    return (xx+.5)*(W/V[0]),(yy+.5)*(H/V[1])
def weights(n):
    if n<5327:return {}
    (cx,cy),(lx,ly),(rx,ry)=positions()[n]
    x,y=grid_low()
    def project(name,u,v,mag=1.,soft=2.,pad=.10):
        source=emitters()[name]
        # The outer segment of the tall flare is covered by the band
        # at the end. Continue it across the open gate at the start.
        M=np.float32([[1.,0.,u*V[0]/W],[0.,1.,v*V[1]/H]])
        a=c.warpAffine(source,M,V,flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
        bound=blur(a,soft)
        field=.49*bound+.51*a
        return mag*np.maximum(0.,field-pad*bound.max())**1.4
    def bell(u,v,dx,dy):
        return np.exp(-.5*(((x-u)/dx)**2+((y-v)/dy)**2))
    # A brief glint travels under the chin before the peripheral orbs
    # resolve. Keep this independent from both the collar and the head.
    k=np.interp(n,[5327,5334,5340,5344,5349,5354,5357,5361,5374],
        [0.,.38,.43,1.,.62,.92,.92,.19,0.])
    xy=np.interp(n,[5327,5340,5344,5350,5356,5362,5374],[848,764,864,881,973,976,1007])
    chin=3.8*float(k)*bell(float(xy),507.,144.,103.)
    chin[chin<.043]=0.
    upper=smooth((n-5335.)/19.)
    amber=smooth((n-5330.)/28.)
    guard=smooth((n-5330.)/11.)
    hot=1.-smooth((n-5368.)/7.)
    light={
       'Haze':np.zeros_like(x)+.037,
       'Chin':chin,
       'Nimbus':guard*project('Nimbus',lx,ly,1.4,3.7,.03),
       'Ember':guard*project('Ember',lx,ly,1.8,2.4,.02),
       'LowerFlame':amber*project('LowerFlame',lx,ly,1.6,2.7,.04),
       'Band':guard*project('Band',rx,ry,1.16,3.,.06),
       'Crown':upper*project('Crown',cx,cy,3.2,2.6,.02),
       'Crescent':guard*(project('Crescent',rx,ry,4.1,2.1,.027)+.91*hot*bell(1895.+rx,231.+ry,80.,102.))}
    # Soften only overlaps. Independent sprites stay easy to cut and move.
    stack=np.stack([v for v in light.values()])
    stack[stack<.011]=0.
    stack/=np.maximum(.0001,stack.sum(0))
    return {k:stack[i] for i,k in enumerate(light)}
def response(n,a,energy,grade):
    # Recover exposure in the pigment layer. Cap the inverse where a
    # near-opaque orange orb completely suppresses the paint.
    amp=unit(P(energy))
    hue=P(grade)
    if n<5327:
        hue=hue+(255.-small(P(a),V))*amp
        amp*=0.
    else:
        shell=smooth((amp.max(2)-.005)/.029)
        hue=hue+(255.-small(P(a),V))*amp*(1.-shell[:,:,None])
        amp*=shell[:,:,None]
    pigment=np.clip(hue/np.maximum(.285,1.-amp),-42.,47.)
    art=u8(P(a)+zoom(pigment,D))
    return art,amp,hue-pigment*(1.-amp),pigment
def flat_board(tint,alpha):
    layer=np.dstack([u8(tint),u8(255.*alpha)])
    return c.copyMakeBorder(layer,1,1,1,1,c.BORDER_REPLICATE)
def exposed(n,deck,amp,residual):
    # Calculate straight RGBA equivalent of each screen term. The local
    # value used to preserve color is sampled from the reconstructed paint,
    # never from a finished frame.
    pre=P(small(deck,NEAR))
    # Opacity coefficients are applied per color. Combining them again
    # multiplies each transmission, preserving exact linear screen order.
    density=-np.log(np.maximum(.001,1.-amp))
    for i,(name,fraction) in enumerate(weights(n).items()):
        if np.max(fraction)<.01:continue
        emission=1.-np.exp(-density*fraction[:,:,None])
        bright=unit(zoom(emission,NEAR))
        level=bright.max(2)
        x,y,w,h=c.boundingRect(np.uint8(level>.00196))
        if w<1 or h<1:continue
        l=max(0,x-2);t=max(0,y-2)
        zone=np.s_[t:y+h+2,l:x+w+2]
        old=pre[zone]
        alpha=level[zone]
        gleam=bright[zone]
        rgb=old+(255.-old)*gleam/np.maximum(.001,alpha[:,:,None])
        plate=flat_board(rgb,alpha)
        old+=(255.-old)*gleam
        yield name,i,plate,2.*l-2.5,2.*t-2.5,2.
    if abs(residual).max()>.33:
        # Residual light above the strongest flare is sparse. Preserve it
        # as a separate, very diffuse layer rather than clip the red peak.
        u=small(pre,RAD)
        excess=zoom(residual,RAD)
        strength=np.maximum(excess/np.maximum(26.,255.-u),-excess/np.maximum(26.,u)).max(2)
        alpha=unit(strength*1.05)
        colour=u+excess/np.maximum(.002,alpha[:,:,None])
        yield 'Gleam',len(SKY),flat_board(colour,alpha),-5.5,-5.5,4.
def sample_lamps(n):
    with np.load(BOOTH/f'{n}.npz') as lamp:
        return P(lamp['beam']),P(lamp['grade'])
def study(ids):
    stats=[];t=time.monotonic()
    for n,q in shots(ids):
        with getcam(n) as camera:a=rebuild(camera)
        e,g=sample_lamps(n)
        pre,bright,tail,tones=response(n,a,e,g)
        before=u8(flood(a,e,g))
        after=pre.copy()
        ambient=np.zeros_like(pre)
        panels=[]
        for name,i,img,x,y,s in exposed(n,pre,bright,tail):
            draw(after,img,(x,y+6.,s,1.,0.),262)
            blank=np.zeros_like(pre)
            draw(blank,img,(x,y+6.,s,1.,0.),262)
            thumb=small(blank,(480,139))
            c.putText(thumb,name,(5,16),0,.43,(128,186,231),1,c.LINE_AA)
            panels.append(thumb)
            draw(ambient,img,(x,y+6.,s,1.,0.),262)
        err=c.absdiff(before,after)
        measure=lambda v:float((P(gray(c.absdiff(q,v)))*mask()).sum()/mask().sum())
        print(n,round(measure(before),3),round(measure(after),3),'layers',len(panels),'delta',np.round([err.mean(),np.percentile(err,99)],3),'sec',round(time.monotonic()-t,1),flush=True)
        if n in (5344,5356,5366,5374):
            panels+=([panels[0]*0]*(-len(panels)%3))
            save(F/f'roles_{n}.jpg',np.vstack([np.hstack(panels[i:i+3]) for i in range(0,len(panels),3)]))
            save(F/f'bokeh_{n}.jpg',np.vstack([pre,ambient,after,u8(P(err)*10.)]))
if __name__=='__main__':study([int(a) for a in sys.argv[1:]] or [5301,5313,5334,5344,5356,5366,5374])
