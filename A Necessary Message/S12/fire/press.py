"""Metered white pigment. The upper/lower inscriptions, the white
flare and the mirrored flame borders use distinct alpha channels.
A scene colour estimate is considered only within the painted edges.
No source RGB crops are written here.
"""
from lamps import *
from filigree import region,stencils,WIDTH,HEIGHT,width_x,paint
from Studio.layers import over
INK=MATS/'impressions'
INK.mkdir(exist_ok=True)
CHECK=(4122,4124,4127,4128,4129,4130,4132,4134,4137,4139,4141,4144,4146,4149,4156,4159,
   4162,4168,4174,4184,4185,4194,4207,4216,4221,4225,4227,4228,4229,4231,4234,4237,
   4240,4244,4247,4250,4251,4252,4254,4258,4264,4275,4280,4281,4282,4285,4288,4291,
   4295,4298,4299,4300,4302,4307,4316,4325,4327)
def tone(n):
    if n<=4127:return P([244.,246.,250.])
    if n<=4160:return P([248.,248.,250.])
    if n<=4228:return P([245.,246.,248.])
    if n<=4232:return P([246.,247.,247.])
    if n<=4281:return P([249.,249.,249.])
    return P([248.,248.,250.]) if n<=4301 else P([247.,247.,248.])
SHADE=P([245.,247.,249.])
def pigment(obs,under,col):
    # Project onto a ray from the painted surface to pure warm white.
    # Measure colour disagreement perpendicular to that ray.
    strength=np.zeros(under.shape[:2],np.float32)
    product=np.zeros_like(strength)
    total=np.zeros_like(strength)
    for k in range(3):
        q=col[k]-P(under[:,:,k])
        d=P(obs[:,:,k])-P(under[:,:,k])
        strength+=q*q
        product+=q*d
        total+=d*d
    value=unit(product/np.maximum(75.,strength))
    error=np.sqrt(np.maximum(0.,(total+value*(strength*value-2.*product))/3.))
    energy=np.sqrt(strength/3.)
    return value,error,energy
def flame(n,pic,under,index,shape):
    # Preserve sharp and defocused brush spots independently; do not
    # carry pieces of the character or the white type through the edge.
    sample=region(pic,index)
    background=region(under,index)
    graded,penalty,energy=pigment(sample,background,SHADE)
    ink,confidence=paint(sample)
    outer=smooth((blur(shape,5.1)-.004)/.054)
    middle=smooth((blur(shape,2.)-.012)/.098)
    cond=unit(.39*outer+.82*middle)
    crown=unit(blur(graded,3.1)/.11)
    support=unit(cond+.73*crown*outer)
    # Occlusion by other white paint: retain the shape of the stencil
    # and assign the remaining pigment to the title.
    wide=blur(c.resize(graded,(54,270),interpolation=c.INTER_AREA),2.45)
    wide=c.resize(wide,(WIDTH,HEIGHT),interpolation=c.INTER_CUBIC)
    cover=smooth((wide-.51)/.27)
    stable=unit(1.08*ink+.09*blur(ink,1.4))*support
    fallback=shape+unit(1.15*confidence-.15)*(stable-shape)*.76
    fallback+=cover*(shape-fallback)
    trusted=smooth((energy-11.)/47.)*smooth((44.-penalty)/31.)
    if n<=4126:
        trusted*=.62
        fallback=.22*stable+.78*shape
    if n>=4229 and index==0:trusted[768:,94:]*=.24
    if 4250<=n<=4281 and index:trusted[421:646,54:]*=.28
    trusted*=1.-.96*cover
    value=fallback+(unit(graded*1.009)*support-fallback)*trusted
    value=unit(value*outer)
    value[value<.014]=0.
    image=encode(SHADE,value)
    if index:image=image[:,::-1].copy()
    return image
def transpose(n,pic,under,stencil,omega):
    for i in (0,1):
        stamp=flame(n,pic,under,i,stencil[i])
        side='E' if i else 'W'
        x=width_x(i)
        omega.unique(f'flame_{side}',79,n,stamp,x,0)
        over(under[:,x:x+WIDTH],stamp)
def impress(n,obs,base,domain):
    m=np.zeros((1080,1920),np.float32)
    x,y,w,h=c.boundingRect(domain)
    if not w:return m
    zone=np.s_[y:y+h,x:x+w]
    site=domain[zone]
    source=obs[zone]
    floor=base[zone]
    a,penalty,energy=pigment(source,floor,tone(n))
    b,g,r=c.split(source)
    low=c.min(c.min(b,g),r)
    sat=c.subtract(c.max(c.max(b,g),r),low)
    # Bright neutral cores are particularly important on the white sleeve.
    purity=smooth((P(low)-194.)/47.)*smooth((43.-P(sat))/34.)
    # A halo around the bright islands preserves the trail's halftone dots.
    island=((low>=168)&(sat<64))|(low>=217)
    bright=spread(np.uint8(island),8)>0
    neutral=smooth((P(low)-67.)/103.)*smooth((86.-P(sat))/52.)
    reliable=smooth((48.-penalty)/29.)*smooth((energy-8.)/41.)
    presence=unit(smooth((a-.046)/.172)+.58*neutral)
    chance=unit(.15+.66*presence+.45*neutral+.28*bright)
    faint=unit((a-.019)*1.022)*chance
    value=(faint*reliable+unit(.83*purity+.13*neutral)*(1.-reliable))
    value=np.maximum(value,.94*purity*smooth((energy-9.)/28.))
    value*=unit((P(site)/255.)*1.05)
    if n>=4129 and n<=4132:value*=unit(.41+.68*bright+.26*neutral)
    value[value<.025]=0.
    m[zone]=value
    return m
def stock(n):
    return P(read(INK/f'white_{surface_at(n)}.png'))/255.
def save_light(rows,a,b):
    np.savez_compressed(TRACK/f'light_{a}_{b}.npz',**{str(n):nodes for n,nodes in rows.items()})
def make(a,b):
    cast=playback()
    frames=[n for n in range(a,b+1) if n not in HOLDS]
    sys.stdout.reconfigure(line_buffering=True)
    stencil=stencils()
    border=Board()
    wash=Board()
    rows={}
    for n,frame in grab(frames,crop=False):
        under=cast.render(n)
        limits=room(n)
        nodes=lamp(frame,under,n,limits)
        rows[n]=nodes.copy()
        apply(wash,n,nodes,under)
        transpose(n,frame,under,stencil,border)
        white=impress(n,frame,under,limits)
        if n>=4128:save(INK/f'white_{n}.png',u8(255.*white))
        if n in CHECK:
            patch=encode(tone(n),white)
            over(under,patch)
            save(STUDY/f'proof_{n}.jpg',np.vstack((frame,under)))
            print(n,'pair',round(float(c.absdiff(frame,under).mean()),3),
                  'emission',round(float(nodes[:,:,3].mean()),2),'type',round(float(white.mean()),3))
        elif n%4==0:print(n,'measured')
    save_light(rows,a,b)
    wash.marked(f'warmth_{a}_{b}')
    border.marked(f'flames_{a}_{b}')
    print(a,b,len(rows),'ready')
RANGES=[(4122,4209),(4210,4228),(4229,4281),(4282,4327)]
def collect():
    flame=Board()
    lamp=Board()
    rows={}
    for a,b in RANGES:
        flame.layers+=initial(BASE/f'flames_{a}_{b}.json')
        lamp.layers+=initial(BASE/f'warmth_{a}_{b}.json')
        nodes=np.load(TRACK/f'light_{a}_{b}.npz')
        rows.update({int(n):nodes[n] for n in nodes})
    assert len(rows)==4327-4122+1-len(HOLDS)
    write(rows)
    lamp.marked('warmth')
    flame.marked('flames')
if __name__=='__main__':
    if len(sys.argv)==1:
        for a,b in RANGES:make(a,b)
        collect()
    elif '--collect' in sys.argv:collect()
    else:
        for k in sys.argv[1:]:make(*RANGES[int(k)])
