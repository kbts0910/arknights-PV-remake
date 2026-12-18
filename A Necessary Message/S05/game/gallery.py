"""Two-depth atmosphere and staircase. Neighbouring stone, mineral
pigment, sky, and a foreground pawn are independent of the central kings.
Sparse survey coordinates are measured in the 816 gate plane.
"""
from sentinels import *
from paintbox import carry,wash_through
from Studio.layers import textures
STEP=[2077,2085,2094,2101,2103,2105,2109,2112,2114,2117,2126,2135,2140,2144]
CLOUD=[2077,2105,2117,2135,2144]
# Far pawn skyline, sunlit terrace lip, scale of the nearest board.
RAILS={2077:(273.,610.,1.24),2085:(272.,589.,1.14),2094:(271.,569.,1.05),
 2101:(270.,550.,.97),2102:(283.,528.,.90),2103:(297.,501.,.84),
 2104:(308.,476.,.74),2105:(315.,464.,.66),2107:(316.,458.,.62),
 2109:(319.,453.,.60),2111:(318.,452.,.58),2112:(320.,449.,.56),
 2113:(326.,443.,.51),2114:(332.,438.,.45),2115:(337.,432.,.39),
 2116:(342.,426.,.34),2117:(343.,423.,.33),2126:(345.,418.,.31),
 2135:(345.,416.,.294),2140:(338.,409.,.283),2141:(332.,404.,.281),
 2142:(327.,396.,.278),2143:(316.,387.,.275),2144:(299.,373.,.272),2145:(286.,354.,.269)}
# Pawn in front of the right gallery. Its opening passes through the
# edge of the gate and its contour recedes behind the royal threshold.
PAWN={2102:(2110.,338.,1.61),2103:(1960.,355.,1.42),2104:(1791.,350.,1.21),
 2105:(1647.,350.,1.095),2106:(1598.,354.,1.04),2107:(1582.,355.,1.025),
 2109:(1567.,359.,1.),2111:(1557.,357.,.98),2112:(1539.,358.,.954),
 2113:(1475.,359.,.85),2114:(1402.,365.,.73),2115:(1334.,365.,.62),
 2116:(1286.,364.,.532),2117:(1276.,365.,.527),2122:(1264.,367.,.517),
 2135:(1244.,365.,.481),2140:(1235.,357.,.464),2143:(1230.,334.,.459),
 2145:(1228.,307.,.451)}
KNOB=[(1496,354),(1502,328),(1517,307),(1544,294),(1583,288),(1610,292),
 (1632,311),(1645,345),(1642,374),(1630,396),(1611,418),(1612,461),
 (1627,508),(1654,548),(1685,572),(1685,584),(1676,597),(1695,621),
 (1695,646),(1686,657),(1653,665),(1581,669),(1517,665),(1469,655),
 (1446,645),(1446,616),(1460,595),(1451,581),(1459,571),(1480,548),
 (1508,507),(1527,458),(1529,419),(1510,394)]
def tween(keys,n):
    a,b,t=window(sorted(keys),surface_at(n))
    return P(keys[a])*(1.-t)+P(keys[b])*t
def rails(n):return tween(RAILS,n)
def rail_remap(src,dst,points):
    # Depth-dependent projection. The horizon, the luminous terrace and
    # the near ledge have separate origins and travel at different rates.
    hs,ls,ns=rails(src)
    hd,ld,nd=rails(dst)
    cs,ss=body_pose(src)
    cd,sd=body_pose(dst)
    x,y=points[...,0],points[...,1]
    h=unit((y-hd)/(ld-hd))
    near=smooth((y-ld)/146.)
    bottom=unit((y-ld)/max(10.,816.-ld))
    gap=(1.-h)*(.53+.47*(ss/sd))+h*(ss/sd)
    mag=(1.-near)*gap+near*(ns/nd)
    v=np.where(y<hd,hs+(y-hd)*(.57+.43*ss/sd),
        np.where(y>ld,ls+(y-ld)*(ns/nd),hs+(ls-hs)*h))
    return np.stack((cs[0]+(x-cd[0])*mag,v),axis=-1)
def shape_for(n):
    x,y,s=tween(PAWN,n)
    return (P(KNOB)-P(PAWN[2109][:2]))*s+P([x,y])
def stone_matte(n):
    if n<2102:return np.zeros((816,1920),np.float32)
    return poly((816,1920),shape_for(n))
def cover_stage(actors,n):
    model=cover(actors,n).astype(np.float32)/255.
    model=np.maximum(model,stone_matte(n))
    model=spread(smooth((model-.02)*8.),6)
    # Slight extra width at the fast entrance of the foreground pieces.
    if 2112<=n<=2117:model=spread(model,12)
    return model
def source_frames():
    actors=Scene(['S05/game/'+name+'.json' for name in ['collision','sentinels']],origin=132,h=816)
    shots=sorted(set(STEP+CLOUD+[2107,2110,2115,2119,2122]))
    for n,f,type0 in guide_frames(shots):
        silhouettes=cover_stage(actors,n)
        yield n,f,type0,silhouettes
def sky(n,f,missing):
    # Make a cloud panorama from uncovered samples above the horizon.
    # Remove actors, caption halo and floating stones before extension.
    h=round(float(rails(n)[0]))+6
    x,y=coords(h,1920)
    image=f[:h].astype(np.float32)
    known=1.-spread(missing[:h],7)
    if n<2102:
        blocked=smooth((x-491.)/130.)*smooth((1411.-x)/130.)
        known*=1.-blocked
    clean=wash_through(image,known,11.)
    # Use a smooth film of ochre over areas exposed by lifting the kings.
    base=np.zeros((h,1920,3),np.float32)
    field0=field(429,(h,1920),103,48)*2.15+field(57,(h,1920),22,17)*.8
    lift=P([98.,113.,128.]) if n<2105 else P([110.,132.,160.])
    if n>=2117:lift=P([122.,147.,177.])
    for i in range(3):base[:,:,i]=lift[i]+field0
    centre=np.exp(-((x-924.)/342.)**2)*smooth((y+47.)/204.)
    if n<2105:base+=centre[:,:,None]*P([25.,44.,68.])
    influence=unit((.55-blur(known,21.))/.43)*smooth((x-383.)/286.)*smooth((1491.-x)/316.)
    weight=unit(.10*blur(influence,12.))
    if n<2105:weight=np.maximum(weight,centre*.53)
    if n>=2105:weight*=.22
    clean+=(base-clean)*weight[:,:,None]
    clean+=field0[:,:,None]*(1.-known[:,:,None])
    if n<2105:
        clean+=centre[:,:,None]*P([7.,13.,21.])
    if n>=2117:
        # Repaint the long title gutters and the crown occlusion with
        # the value sampled at the clear edge of the sky.
        t=smooth((x-1298.)/217.)
        edge=blur(clean[:,-121:],12.).mean(1)[:,None,:]
        brush=field(461,(h,1920),94,43)*2.3+field(572,(h,1920),37,17)*.73
        wash=edge+brush[:,:,None]-smooth((1671.-x)/284.)[:,:,None]*P([3.,4.,5.])
        clean+=(wash-clean)*t[:,:,None]*.86
    clean[-21:]=blur(clean[-21:],2.9)
    # The skyline is blended over a narrow soft continuation.
    tail=np.repeat(blur(clean[-24:],5.)[-1:],52,axis=0)
    asset=np.vstack((clean,tail))
    return u8(asset)
def cliff(n,f,title,cuts):
    mask=np.maximum(spread(title,2),cuts)
    bottom=int(round(float(rails(n)[0])))-10
    # Only the masonry below the skyline contributes to the scenery.
    x,y=coords()
    # Remove the last outlines underneath the central stone and chips.
    uv,s=body_pose(n)
    dx=(x-uv[0])/s
    dy=(y-uv[1])/s
    centre=(np.hypot(dx/334.,(dy-40.)/163.)<.97)&(dy<188.)
    mask=np.maximum(mask,np.float32(centre))
    # The aperture blocks the right edge of the near court during entry.
    if 2113<=n<=2116:mask=np.maximum(mask,spread(cuts,8))
    fill0=fill(f,mask)
    shade=fill0.astype(np.float32)
    # Blend the underpainting in luminance rather than stamping the
    # shape of the missing lettering onto the stone.
    broad=c.resize(blur(c.resize(shade,(384,163),interpolation=c.INTER_AREA),2.25),FRAME)
    q=blur(mask,5.3)
    shade+=(broad-shade)*q[:,:,None]*.69
    grain=field(811,(816,1920),2,3)*1.41+field(83,(816,1920),9,7)*.8
    shade+=grain[:,:,None]*q[:,:,None]
    # Continue a narrow rim of the lit step across the hidden areas.
    horizon,lip,near=rails(n)
    xnorm=(x-uv[0])/s
    ynorm=(y-lip)/s
    light=smooth((ynorm+80.)/21.)*smooth((1.-ynorm)/4.)*smooth((403.-abs(xnorm))/104.)
    light*=np.exp(-((xnorm-16.)/221.)**2-.4*((ynorm+44.)/68.)**2)
    ground=P([28.,28.,29.])[None,None]+light[:,:,None]*P([139.,177.,201.])
    strip=mask*smooth((y-lip+63.*s)/(10.*s))*smooth((lip+9.*s-y)/(10.*s))*smooth((359.-abs(xnorm))/83.)
    shade+=(ground-shade)*strip[:,:,None]*.51
    # Natural grain in the foreground fades into the dark aperture.
    return u8(shade[bottom:])
def compile_materials():
    home=BATTLE/'set'
    home.mkdir(exist_ok=True)
    glints=[]
    for n,f,types,hold in source_frames():
        if n in CLOUD:
            sky_layer=sky(n,f,np.maximum(hold,types))
            save(home/f'cloud_{n}.png',sky_layer)
        if n in STEP:
            deck=cliff(n,f,types,hold)
            save(home/f'cliff_{n}.png',deck)
        if 2105<=n<=2126:glints.append((n,f.copy(),types.copy()))
        print('backcloth',n,flush=True)
    pawn_finish(glints)
def pawn_finish(survey):
    x,y,s=PAWN[2109]
    corner=P([1410.,258.])
    w,h=316,441
    ink=blur(poly((h,w),P(KNOB)-corner),1.56)
    valid=np.zeros((h,w),np.float32)
    surface=np.zeros((h,w,3),np.float32)
    for n,f,mask in survey:
        u,v,k=tween(PAWN,n)
        M=mat(x-corner[0],y-corner[1])@np.diag([1./k,1./k,1.])@mat(-u,-v)
        local=camera(f,M,(w,h))
        quality=camera(1.-spread(mask,3),M,(w,h))
        power=quality/(1.+abs(n-2109)*.049)
        if n==2109:power*=2.
        keep=power>valid
        surface[keep]=local[keep]
        valid[keep]=power[keep]
    colour=diffuse(surface,ink*unit(valid*1.49))
    xx,yy=coords(h,w)
    fog=np.exp(-((yy-105.)/103.)**2)
    base=P([23.,22.,20.])+fog[:,:,None]*P([50.,36.,32.])
    lower=smooth((yy-167.)/72.)*(1.-smooth((yy-321.)/45.))
    blend=unit(lower*.69+(1.-smooth(valid/.3)))
    colour+=(base-colour)*blend[:,:,None]
    save(BATTLE/'set'/'aisle.png',encode(colour,ink))
def pawn_trace(cam):
    img=read(BATTLE/'set'/'aisle.png')
    keys=[]
    for n in range(2102,2146):
        x,y,s=tween(PAWN,n)
        top=P([x,y])+(P([1410.,258.])-P(PAWN[2109][:2]))*s
        key=[n,top[0],top[1]+132.,s,1.,0.]
        if n<=2105:
            cam.put('gallery_rush_'+str(n),66.,blur_sweep(img,3.4),[key],trim=False)
        else:keys.append(key)
    cam.track('gallery_jet',(BATTLE/'set'/'aisle.png').relative_to(ROOT).as_posix(),66.,keys)
def cloud_trace(cam):
    for i,n in enumerate(CLOUD):
        file=BATTLE/'set'/f'cloud_{n}.png'
        w,h=read(file).shape[:2][::-1]
        lo=2077 if not i else CLOUD[i-1]
        hi=2145 if i+1==len(CLOUD) else CLOUD[i+1]
        keys=[]
        for j in range(lo,hi+1):
            # Dissolve only through the rapid shift of perspective.
            blend=1. if i==0 else smooth((j-max(lo,n-7))/min(7,n-lo))
            mag=1.04+.014*(n-j)/14.+max(0.,(rails(j)[0]-rails(n)[0])/(h+12))
            x=960.-(w*mag*.5)+(j-n)*.5
            y=132.+min(0.,rails(j)[0]-(h-54.)*mag)
            keys.append([j,x,y,mag,float(blend),0.])
        cam.track('cyclorama_'+str(n),file.relative_to(ROOT).as_posix(),7.+i*.05,keys)
@lru_cache(2)
def step(n):return read(BATTLE/'set'/f'cliff_{n}.png')
def painted_stone(n):
    a,b,t=window(STEP,surface_at(n))
    y0=int(round(float(rails(n)[0])))-10
    h=816-y0
    x,y=coords(h,1920)
    point=np.stack((x,y+y0),axis=2)
    def observe(k):
        stone=step(k)
        uv=rail_remap(k,n,point)
        uv[:,:,1]-=816-stone.shape[0]
        img=c.remap(stone,uv,None,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
        margin=np.minimum(uv[:,:,0],1919.-uv[:,:,0])
        quality=smooth((margin+34.)/75.)*smooth((stone.shape[0]+21.-uv[:,:,1])/52.)
        return img,quality
    first,w0=observe(a)
    if a==b:frame=first
    else:
        second,w1=observe(b)
        u=smooth(t)
        color=u*(.022+w1)/((1.-u)*(.022+w0)+u*(.022+w1))
        frame=u8(first+(second.astype(np.float32)-first)*color[:,:,None])
    # The first rows are a separate feather to avoid truncating the ridge.
    m=smooth((y-4.)/22.)
    return frame,m,y0
def stage():
    scene=Board()
    cloud_trace(scene)
    pawn_trace(scene)
    for n in range(2077,2146):
        if n in HOLDS:continue
        stone,alpha,top=painted_stone(n)
        scene.unique('ridge',12,n,encode(stone[:32],alpha[:32]),0,132+top)
        scene.unique('terrace',11,n,stone[32:],0,132+top+32,kind='jpg')
        if n%10==0:print(n,flush=True)
    scene.hold('last_breath',5,np.full((816,1920,3),(17,15,14),np.uint8),2146,2146,0,132)
    scene.marked('gallery')
def repaint_sky():
    actors=Scene(['S05/game/'+name+'.json' for name in ['collision','sentinels']],origin=132,h=816)
    for n,f,types in guide_frames(CLOUD):
        hold=cover_stage(actors,n)
        rebuilt=sky(n,f,np.maximum(hold,types))
        save(BATTLE/'set'/f'cloud_{n}.png',rebuilt)
if __name__=='__main__':
    if '--sky' in sys.argv:repaint_sky()
    else:
        if '--play' not in sys.argv:compile_materials()
        stage()
