"""Lit and shadowed court for F1898-1961.
A quadrilateral defines the front stone, its texture and shadow use a
separate projection. Behind it the horizon and lower ledge have distinct
velocity curves keyed to the orbit.
"""
from orbit_fragments import *
from Studio.layers import Scene
from exposure import cover
from table import blur_sweep
BACK=ORB/'gallery'
BACK.mkdir(parents=True,exist_ok=True)
FACE={
1898:[[285,-14],[458,49],[459,275],[284,267]],
1900:[[245,56],[423,99],[480,308],[297,306]],
1902:[[233,94],[407,139],[495,325],[302,324]],
1904:[[220,128],[395,162],[509,334],[314,336]],
1907:[[215,159],[383,187],[519,340],[323,346]],
1911:[[207,181],[395,205],[529,343],[337,351]],
1916:[[206,195],[397,216],[535,346],[347,354]],
1921:[[205,202],[399,221],[540,348],[350,355]],
1927:[[205,211],[399,228],[543,350],[353,355]],
1934:[[204,216],[401,231],[546,350],[358,356]],
1941:[[204,230],[402,241],[552,352],[365,357]],
1947:[[203,246],[406,253],[558,352],[374,357]],
1952:[[203,266],[406,270],[565,351],[392,357]],
1956:[[204,288],[410,287],[572,351],[407,357]],
1959:[[202,311],[412,305],[580,349],[429,354]],
1961:[[209,334],[411,321],[585,347],[446,355]]}
# Left skyline height, right skyline height, height of near leading rim.
EDGE={
 1898:(-66.,32.,279.),1900:(-64.,66.,313.),1904:(-56.,83.,335.),
 1907:(-46.,87.,346.),1911:(-29.,90.,350.),1916:(-24.,92.,351.),
 1921:(-21.,100.,352.),1934:(-13.,105.,354.),1941:(1.,117.,354.),
 1947:(43.,139.,354.),1952:(85.,158.,354.),1956:(147.,189.,354.),
 1959:(212.,231.,354.),1961:(260.,277.,355.)}
STUDIES=sorted(EDGE)
SIZE=520
QUAD=P([[0.,0.],[SIZE-1,0.],[SIZE-1,SIZE-1],[0.,SIZE-1]])
def t0(n):return 1898 if n==1899 else surface_at(n)
def face(n):return keyed(FACE,t0(n))*2.
def edge(n):return keyed(EDGE,t0(n))*2.
def backplate_coord(a,b,points):
    start=edge(a)
    end=edge(b)
    uv=points.copy()
    x,y=points[...,0],points[...,1]
    # The missing skyline is above frame at the start of the turn.
    h1=start[0]+(start[1]-start[0])*unit((x-300.)/1220.)
    h2=end[0]+(end[1]-end[0])*unit((x-300.)/1220.)
    r=unit((y-h2)/(end[2]-h2))
    z=unit(y/798.)
    overhang=(1.-r)*(h1-h2)+r*(start[2]-end[2])
    apron=smooth((y-end[2])/102.)
    q=keyed(FACE,t0(a))-keyed(FACE,t0(b))
    pan=2.*(q[0,0]*(1.-r)+q[2,0]*r)
    uv[...,0]+=pan*(.87-.46*z)+.16*overhang*(x-972.)/907.
    uv[...,1]+=overhang*(1.-.67*apron)
    return uv
def hem(img,known,grain=.50):
    painted=carry(img,known)
    raw=blur(painted,3.5)
    edge=unit((1.-known)*1.06)
    painted+=(raw-painted)*edge[:,:,None]*.74
    if grain:
        rough=field(483,known.shape,2)*grain+field(49,known.shape,9,4)*(1.45*grain)
        painted+=rough[:,:,None]*(1.-known[:,:,None])
    return painted
def tile(n,img,keep):
    poly0=face(n)
    M=c.getPerspectiveTransform(poly0,QUAD)
    pigment=camera(img,M,(SIZE,SIZE),border=c.BORDER_REPLICATE)
    mask=camera(keep,M,(SIZE,SIZE))
    x,y=coords(SIZE,SIZE)
    # The near rim and deep contact shadow move independently of the
    # crack pattern. Keep an interior margin around the survey window.
    valid=mask*smooth((x-7.)/14.)*smooth((511.-x)/15.)
    valid*=smooth((y-6.)/13.)*smooth((510.-y)/17.)
    top=hem(pigment,valid,.94)
    return u8(top)
def plates():
    cast=Scene(['S05/game/orbit_actors.json','S05/game/orbit_fragments.json'],origin=132,h=816)
    for n,img0 in grab(STUDIES,crop=False):
        img=img0[132:948]
        title=read(GUIDES/f'reserve_{n}.png').astype(np.float32)/255.
        objects=cover(cast,n).astype(np.float32)/255.
        original=spread(unit((objects-.03)*6.),9)
        guard=np.maximum(original,spread(title,1))
        silhouette=poly((816,1920),face(n))
        keep=1.-guard
        block=tile(n,img,keep)
        save(BACK/f'light_{n}.png',block)
        # Central stone and actors have no baked counterpart in the face
        # of the distant scenery.
        known=keep*(1.-spread(silhouette,3))
        backdrop=hem(img,known,.87)
        x,y=coords()
        shadow=smooth((582.-x)/104.)*smooth((y-217.)/138.)*smooth((n-1900.)/8.)
        # Continue dense smoke, with no seam at the ends of the aperture.
        mist=unit(1.-known)*smooth((y+28.)/68.)*smooth((635.-y)/86.)
        backdrop+=field(861,(816,1920),77,53)[:,:,None]*mist[:,:,None]*1.31
        # Split at the foreground lip, retaining 10px of overlap.
        boundary=round(float(edge(n)[2]))
        save(BACK/f'slope_{n}.png',u8(backdrop[:boundary+7]))
        save(BACK/f'step_{n}.png',u8(backdrop[boundary-7:]))
        print('survey',n,flush=True)
@lru_cache(3)
def half(k,tag):
    return read(BACK/f'{tag}_{k}.png')
def interval(n):
    return window(STUDIES,t0(n))
def shade(n):
    a,b,t=interval(n)
    top=c.addWeighted(half(a,'light'),1.-t,half(b,'light'),t,0)
    pts=face(n)
    origin=np.int32(pts.min(0))-4
    last=np.int32(pts.max(0))+5
    w,h=last-origin
    target=P(pts-origin)
    M=c.getPerspectiveTransform(QUAD,target)
    im=camera(top,M,(w,h),border=c.BORDER_REPLICATE)
    mask=blur(poly((h,w),target),1.26)
    return encode(im,mask),origin
def layer(n,tag,y0,y1):
    a,b,t=interval(n)
    def sample(k):
        pic=half(k,tag)
        if k==n or t0(n)==k:return pic
        v0=0 if tag=='slope' else 816-pic.shape[0]
        uv=paint(1920,y1-y0,lambda p:backplate_coord(k,n,p)-P([0.,v0]),0.,float(y0),cells=11.)
        return c.remap(pic,uv,None,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
    base=sample(a)
    if a==b:return base
    alt=sample(b)
    u=smooth(t)
    return c.addWeighted(base,1.-u,alt,u,0)
def drama():
    stage=Board()
    for n in range(1898,1962):
        if n in HOLDS:continue
        level=round(float(edge(n)[2]))
        skyline=layer(n,'slope',0,level+7)
        near=layer(n,'step',level-7,816)
        if n==1899:
            skyline=blur_sweep(skyline,4.)
            near=blur_sweep(near,4.)
        stage.unique('incline',7.,n,skyline,0,132,kind='jpg')
        stage.unique('overhang',8.,n,near,0,132+level-7,kind='jpg')
        main,origin=shade(n)
        if n==1899:main=blur_sweep(main,3.15)
        stage.unique('front_slab',16.,n,main,origin[0],132+origin[1])
        if n%10==0:print('orbit',n,flush=True)
    stage.marked('orbit_court')
if __name__=='__main__':
    if '--play' not in sys.argv:plates()
    drama()
