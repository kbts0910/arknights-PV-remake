"""Drifting edge filigree and aperture. Construction uses sparse
exposures to restore the continuous ornament before varying its focus.
"""
from board import *
from drift import sides
from Studio.layers import over
PATTERN=BASE/'engraving'
PATTERN.mkdir(exist_ok=True)
SH=(898,310)
GUIDES=[1898,1899,1900,1904,1906,1908,1910,1912,1914,1916,1918,1921,
        1927,1931,1935,1939,1963,1967,1971,1975,1979,1984,1988,
        1992,1994,1997,2000,2003,2006,2009,2011,2013]
def offset(n):
    return round(nmap(n,{1898:0,1899:6,1900:9,1901:11,1902:13,1903:15,
       1908:19,1913:22,1923:30,1938:39,1953:46,1968:54,1983:61,
       1998:69,2010:74,2015:76}))
def ground(picture):
    p=picture[:,:,1].astype(np.float32)
    base=shrink(blur(p,.6),9)
    use=unit((p-base-2.)/np.maximum(55.,211.-base))
    light=smooth((156.-base)/49.)
    return use,light,base
def draw():
    group=[]
    merit=[]
    for n,f in grab(GUIDES,crop=False):
        move=offset(n)
        for right,view in enumerate(sides(f)):
            a,b,g=ground(view)
            slide=1 if n>=1961 else 0
            x=(3-slide) if right else -slide
            z=np.full(SH,np.nan,'float32')
            obs=a*unit(.98+b*.02)
            obs[b<.7]=np.nan
            if right:obs[:,0:x]=np.nan
            else:obs[:,x+310:]=np.nan
            z[move:move+816]=np.roll(obs,-x,axis=1)
            # Sharp chips are best preserved by selecting high-frequency
            # islands, treating the first pair of clean views as primary.
            age=n-START
            visible=np.arange(SH[0])[:,None]
            energy=abs(a-blur(a,.83))
            local=blur(energy,7.1)*smooth((109.-g)/59.)
            local+=blur(a,5.)*.011
            score=np.zeros(SH,np.float32)
            score[move:move+816]=np.roll(local,-x,axis=1)
            early=1.-smooth((visible-787.)/24.)
            score*=1.-early*(.29*smooth((age-1.)/9.)+.36*smooth((age-18.)/28.))
            score*=smooth(np.minimum(visible-move,816+move-visible)/13.)*.25+.75
            group.append(z)
            merit.append(score)
    raw=np.asarray(group,np.float32)
    raw=np.where(np.isfinite(raw),raw,-1.)
    ordered=np.sort(raw,axis=0)
    valid=(raw>=0.).sum(0)
    count=len(group)
    def level(q):
        y,x=np.indices(SH)
        return ordered[np.clip(count-1-np.rint(valid*q).astype('int32'),0,count-1),y,x]
    # The two narrow white strokes crossing each other must remain
    # distinct. Using a broad union here makes them look like one flame.
    broad=level(.35)
    high=level(.15)
    yy,xx=np.indices(SH)
    support=blur(unit(.62*broad+.38*high),4.2)
    support=smooth((support-.048)/.105)*smooth((291.-xx)/11.)
    energy=np.stack(merit)
    winner=energy.argmax(0)
    chosen=raw[winner,yy,xx]
    thin=unit((chosen-.023)*1.05)
    ink=unit(thin*support)
    # The entering tail sits outside the aperture for the first exposure.
    ink*=smooth((895.-yy)/3.)
    save(PATTERN/'ornament.png',u8(ink*255.))
    # Record a small low-res focus map instead of carrying the camera
    # print in a sprite. Independent left and right visual focus.
    phases=[]
    for n,frame in grab(range(1898,2016),crop=False):
        j=offset(n)
        pair=[]
        for right,im in enumerate(sides(frame)):
            q=im[:,:,1].astype(np.float32)
            dust=abs(q-blur(q,1.28))
            exp=blur(dust,6.1)
            contrast=np.abs(ink-blur(ink,1.28))[j:j+816]
            pressure=blur(contrast,6.1)
            opacity=unit((exp-1.34)/(np.maximum(2.3,174.*pressure)))
            field0=blur(opacity,5.)
            gain=smooth((field0-.145)/.536)
            pair.append(c.resize(gain,(27,69),interpolation=c.INTER_AREA))
        phases.append(np.hstack(pair))
    phases=np.asarray(phases)
    phases[3:6]=np.linspace(phases[2],phases[6],5)[1:-1]
    phases[24:27]=np.linspace(phases[23],phases[27],5)[1:-1]
    phases[-1]=phases[-2]
    save(PATTERN/'focus.png',u8(np.vstack(phases)*255.))
def bake(p):
    mat=read(PATTERN/'ornament.png').astype(np.float32)/255.
    focus=read(PATTERN/'focus.png').reshape((-1,69,54)).astype(np.float32)/255.
    y,x=np.indices((816,310),np.float32)
    for n,frame in grab(range(START,2016),crop=False):
        if n in HOLDS:continue
        t=n-START
        pos=offset(n)
        for side,label in enumerate(('left','right')):
            lift=.35*np.sin(t*.082+y*.012+side*.745)
            drift=.37*np.sin(x*.023+y*.009+t*.079+side*.73)
            trim=1.1 if n>=1959 else 0.
            xx=x-((3.-trim) if side else -trim)+lift
            yy=y+pos+drift
            dry=c.remap(mat,xx,yy,c.INTER_LINEAR)
            strong=field(904+side+t//3,dry.shape)
            pigment=unit(np.power(dry,1.42)*1.07+strong*.096*smooth(blur(dry,2.1)*2.57))
            smoke=blur(np.power(dry,1.4),3.69)
            w=c.resize(focus[t,:,side*27:(side+1)*27],(310,816),interpolation=c.INTER_CUBIC)
            w=smooth((w-.04)/.9)
            # Keep density in the high-frequency nicks as the rack moves.
            photo=sides(frame)[side].astype(np.float32)
            red=photo[:,:,2]
            blue=photo[:,:,0]
            # Fit only the colour temperature of the illuminated tips;
            # no original image pixels feed the rendered scroll texture.
            weight=unit(dry*2.)*smooth((photo[:,:,1]-74.)/107.)
            k=c.resize(weight,(17,39),interpolation=c.INTER_AREA)
            warmth=c.resize(weight*unit((red-blue+6.)/56.),(17,39),interpolation=c.INTER_AREA)
            level=blur(warmth,1.4)/np.maximum(.00021,blur(k,1.4))
            glow=unit(c.resize(level,(310,816),interpolation=c.INTER_CUBIC))
            alpha=unit(1.*pigment*w+smoke*(1.-w)*(.83+.31*glow))
            highlight=unit((alpha-.16)*1.6)
            albedo=np.dstack((184.+8.*highlight,200.+6.*highlight,181.+19.*highlight))
            color=albedo+np.float32([4.,8.,5.])*w[:,:,None]
            color+=np.float32([4.,-3.,-21.])*(1.-w[:,:,None])
            color+=np.float32([-13.,14.,54.])*glow[:,:,None]
            alpha=unit(alpha*(1.+.055*glow))
            texture=encode(color,alpha)
            if side:texture=texture[:,::-1]
            p.unique('flame_'+label,141,n,texture,1610 if side else 0,132)
        if n%20==0:print('border',n,flush=True)
def main():
    if '--bake' not in sys.argv:draw()
    deck=Board()
    bake(deck)
    deck.marked('border')
if __name__=='__main__':main()
