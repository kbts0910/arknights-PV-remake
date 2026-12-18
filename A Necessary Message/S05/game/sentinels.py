"""Two foreground sentinels. The crackle and varnish are surveyed
locally across disocclusions, then each piece is painted only once.
"""
from collision import *
FACES=[2117,2120,2122,2127,2131,2136,2140,2142,2144]
AXIS=973.
L_SHAPE=[(400,61),(412,55),(439,52),(465,55),(484,64),(467,92),
  (486,95),(492,101),(492,132),(470,134),(478,147),(486,156),
  (507,169),(522,190),(521,214),(506,233),(499,250),(494,276),
  (505,279),(505,293),(496,294),(496,305),(491,305),(491,326),
  (531,345),(531,351),(493,359),(492,396),(498,452),(511,497),
  (527,527),(544,549),(535,555),(518,560),(519,574),(541,588),
  (554,614),(554,647),(542,657),(504,669),(448,675),(387,670),
  (355,661),(342,648),(342,617),(349,598),(365,582),(373,567),
  (360,559),(354,555),(372,527),(385,502),(396,466),(400,428),
  (401,360),(363,349),(363,345),(404,327),(404,305),(396,304),
  (396,294),(385,294),(385,278),(398,278),(395,252),(386,233),
  (370,216),(364,197),(369,181),(385,165),(385,154),(404,150),
  (416,139),(418,134),(393,131),(393,94),(417,94)]
CROWN_LEFT=P([442.5,138.5])
CROWN_RIGHT=P([1504.5,138.5])
def position(n,side):
    xy,s=crown_pose(n)
    if side:xy[0]=1920.-xy[0]+26.*s
    return xy,s
def sample_pose(n,side):
    uv,s=position(n,side)
    anchor=CROWN_RIGHT if side else CROWN_LEFT
    dx,dy=uv-anchor*s
    return np.float64([[s,0.,dx],[0.,s,dy],[0.,0.,1.]])
def sculpture(views,side):
    xx=P(L_SHAPE).copy()
    anchor=CROWN_LEFT.copy()
    if side:
        xx[:,0]=2.*AXIS-xx[:,0]
        xx[:,1]+=5.*smooth((170.-xx[:,1])/75.)
        anchor=CROWN_RIGHT.copy()
    pad=P([149.,119.])
    top=np.int32(np.floor(anchor-pad))
    w,h=296,704
    shape=(h,w)
    contour=blur(poly(shape,xx-top),.94)
    rows=[]
    static=np.zeros((*shape,3),np.float32)
    valid=np.zeros(shape,np.float32)
    for n,(f,mask) in views.items():
        inv=np.linalg.inv(sample_pose(n,side))
        mapping=mat(*-top)@inv
        model=camera(f,mapping,(w,h))
        clear=camera(1.-spread(mask,3),mapping,(w,h))
        # The high-contrast outside of a white stroke is also excluded.
        power=clear*(1./(1.+abs(n-2122)*.062))
        if n==2122:power*=1.52
        change=power>valid
        valid[change]=power[change]
        static[change]=model[change]
    known=unit(valid*1.01)*contour
    missing=1.-smooth(known/.51)
    if side:
        # Isolated glossy highlight on dark stone. The lower body is
        # veiled by type for almost the entire move.
        g=static[:,:,1]
        missing=np.maximum(missing,smooth((g-93.)/18.)*smooth((np.arange(h)[:,None].astype(np.float32)-218.)/66.))
    fill0=diffuse(static,1.-missing)
    a=static*(1.-missing[:,:,None])+fill0*missing[:,:,None]
    x,y=coords(h,w)
    damping=smooth((y-229.)/42.)*smooth((431.-y)/66.)
    if not side:
        tone=.81+.27*np.cos((x-188.)/62.)
        stain=P([27.,30.,33.])[None,None]*tone[:,:,None]
        d=smooth((y-306.)/67.)*smooth((442.-y)/66.)
        weight=d*missing*.5
        a+=(stain-a)*weight[:,:,None]
    else:
        floor=unit((y-383.)/160.)
        stain=P([56.,44.,36.])[None,None]+P([-41.,-31.,-24.])[None,None]*floor[:,:,None]
        a+=(stain-a)*(missing*.52)[:,:,None]
    if not side:
        # Cover the small patches that are always hidden by the serif
        # through the whole orbit. Continue the rounded neck, bronze
        # rim, and travertine texture across those disocclusions.
        band=smooth((y-276.)/15.)*smooth((433.-y)/31.)
        mid=151.+.027*(y-298.)
        glow=np.exp(-((x-mid-32.)/28.)**2)
        body=P([27.,22.,20.])[None,None]+glow[:,:,None]*P([26.,39.,48.])[None,None]
        rim=np.exp(-((y-304.)/8.3)**2)*np.exp(-((x-mid-14.)/62.)**2)
        body+=P([84.,119.,146.])[None,None]*rim[:,:,None]
        patina=field(620,(h,w),4,6)*2.5+field(629,(h,w),18,13)*3.3
        body+=patina[:,:,None]
        a+=(body-a)*band[:,:,None]*.959
    else:
        a=blur(a,.49)
    extra=field(321+side,shape,3,2)*1.52+field(871+side,shape,1)*.83
    a+=extra[:,:,None]*missing[:,:,None]
    mask=blur(contour,.62)
    path=BATTLE/('warden_black.png' if side else 'warden_pale.png')
    save(path,encode(a,mask))
    save(WORK/('deep_king.jpg' if side else 'thin_king.jpg'),u8(a*mask[:,:,None]+62.*(1.-mask[:,:,None])))
    return path,top-anchor
def foreground():
    cabinet=Board()
    views={n:(f.copy(),a.copy()) for n,f,a in guide_frames(FACES)}
    for side in (0,1):
        file,offset=sculpture(views,side)
        raw=read(file)
        label='ebony_sentinel' if side else 'ivory_sentinel'
        keys=[]
        for n in range(2112,2146):
            xy,s=position(n,side)
            x,y=xy+offset*s
            key=[n,x,132.+y,s,1.,0.]
            if n<=2116:
                focus={2112:8.,2113:6.8,2114:5.,2115:3.,2116:1.1}[n]
                sample=blur_sweep(raw,focus)
                cabinet.put(label+'_rush_'+str(n),90.,shade_fade(sample,.5*focus),[key],trim=False)
            else:keys.append(key)
        cabinet.track(label,file.relative_to(ROOT).as_posix(),90.,keys)
    cabinet.marked('sentinels')
if __name__=='__main__':foreground()
