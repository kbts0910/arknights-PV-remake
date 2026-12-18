"""The three closer courts: a raking view of scored squares, a shaded
chessboard, and a backlit side elevation.  The side elevation is stitched
in two different planes and the backlight travels across the stone.
"""
from close_flight import *
from exposure import cover
CASE=ORB/'close'
CASE.mkdir(parents=True,exist_ok=True)
SIGHT=RUBBLE+KNIGHT
# upper rear edge, near corner, band split: half-size layout coordinates
CAMERA={
1962:(444,46,352,333,184),1963:(414,28,322,361,184),1964:(413,29,334,349,184),1967:(390,8,316,367,184),
1971:(383,4,313,372,184),1976:(375,4,309,375,184),
1977:(481,31,163,405,182),1980:(429,48,182,393,182),
1986:(407,62,185,368,182),1991:(402,63,183,361,182),1994:(399,63,184,359,182)}
# Ledge below the exploding pair and a faint roundel in the back row.
DOT={1995:(743.,758.),1996:(693.,740.),1998:(665.,734.),2001:(651.,731.),
     2006:(636.,729.),2010:(624.,726.),2013:(612.,722.),2014:(601.,719.),2015:(580.,716.)}
THROUGH=[1996,1998,2001,2006,2010,2013]
def actor_path():
    return Scene(['S05/game/close_actors.json','S05/game/close_flight.json'],origin=132,h=816)
def view(n,img,cast):
    missing=read(GUIDES/f'reserve_{n}.png').astype(np.float32)/255.
    held=cover(cast,n).astype(np.float32)/255.
    silhouette=spread(unit((held-.04)*9.),7)
    matter=np.maximum(silhouette,spread(missing,1))
    return img[132:948],1.-matter
def survey():
    cast=actor_path()
    x,y=coords()
    for n,img0 in grab(SIGHT,crop=False):
        image,keep=view(n,img0,cast)
        if n<=1976:
            # Lift the shadow of the nearest black stone onto a separate
            # control. Recreate the exposed patch of granite underneath.
            q=keyed(FALLEN_RAIL,n)
            shadow=np.hypot((x-q[0]*2.+37.)/127.,(y-q[1]*2.-177.)/87.)
            keep*=smooth((shadow-.82)/.28)
            keep*=1.-smooth((198.-np.hypot((x-1038.)*.94,y-331.))/38.)
            keep*=1.-smooth((158.-np.hypot(x-q[0]*2.,(y-q[1]*2.)*.92))/25.)
        else:
            # The passing rear pawn has a movable contact highlight.
            ax,ay,_,_,_=keyed(CAMERA,n)
            keep*=1.-smooth((77.-abs(x-ax*2.))/18.)*smooth((ay*2.+9.-y)/11.)
        broad=wash_through(image,keep,8.)
        uncertain=blur(1.-keep,2.9)
        if n<=1976:
            light=np.exp(-((x-980.)/387.)**2-((y-493.)/129.)**2)
            wash=P([39.,43.,39.])+light[:,:,None]*P([156.,190.,218.])
            affected=np.exp(-((x-1008.)/235.)**4-((y-418.)/197.)**4)
            broad+=(wash-broad)*affected[:,:,None]*.54
            marble=np.exp(-((x-q[0]*2.)/197.)**4-((y-q[1]*2.-166.)/132.)**4)
            grit=field(462,(816,1920))*21.+field(348,(816,1920),3)*12.
            mineral=P([50.,61.,62.])+grit[:,:,None]
            broad+=(mineral-broad)*marble[:,:,None]*.83
        else:
            glow=np.exp(-((x-940.)/109.)**2-((y-164.)/91.)**2)
            wash=P([32.,28.,26.])+glow[:,:,None]*P([86.,112.,135.])
            affected=uncertain*smooth((686.-np.abs(x-966.))/248.)
            broad+=(wash-broad)*affected[:,:,None]*.45
        grain=field(69,(816,1920))*1.44+field(71,(816,1920),3,4)*1.11
        broad+=grain[:,:,None]*uncertain[:,:,None]
        split=round(float(keyed(CAMERA,n)[4]*2.))
        save(CASE/f'rows_{n}.png',u8(broad[:split+20]))
        save(CASE/f'square_{n}.png',u8(broad[split-20:]))
        print('cut',n,flush=True)
def translate(n,k,p):
    dst=keyed(CAMERA,n)*2.
    src=keyed(CAMERA,k)*2.
    x,y=p[...,0],p[...,1]
    horizon=1.-smooth((y-102.)/524.)
    diff=src-dst
    vx=.82*diff[0]*horizon+.97*diff[2]*(1.-horizon)
    vy=diff[1]*horizon+diff[3]*(1.-horizon)
    return p+np.stack((vx,vy),axis=-1)
@lru_cache(6)
def sheet(n,tag):return read(CASE/(tag+'_'+str(n)+'.png'))
def sample(n):
    group=RUBBLE if n<1977 else KNIGHT
    a,b,t=window(group,surface_at(n))
    if n==1963:t=.87
    split=round(float(keyed(CAMERA,n)[4]*2.))
    def plane(tag,top,bottom):
        def transfer(k):
            pic=sheet(k,tag)
            if k==n:return pic
            start=0 if tag=='rows' else 816-pic.shape[0]
            uv=paint(1920,bottom-top,lambda pts:translate(n,k,pts)-P([0.,start]),0.,float(top))
            return c.remap(pic,uv,None,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
        img=transfer(a)
        if a==b:return img
        future=transfer(b)
        u=smooth(t)
        return c.addWeighted(img,1.-u,future,u,0)
    return plane('rows',0,split+20),plane('square',split-20,816),split-20
def court(cam):
    for n in range(1962,1995):
        if n in HOLDS:continue
        rows,near,y=sample(n)
        cam.unique('rear_rows',7.,n,rows,0,132,kind='jpg')
        cam.unique('near_square',9.,n,near,0,132+y,kind='jpg')
    x,y=coords(229,353)
    x-=177.
    y-=114.
    radius=np.hypot((x+y*.42)/111.,y/88.)
    spot=unit(.99*smooth((1.06-radius)/.16)+.14*np.exp(-radius**2))
    shade=encode([17.,15.,15.],spot*.944)
    keys=[]
    for n in range(1962,1977):
        u,v=keyed(FALLEN_RAIL,n)[:2]*2.
        keys.append([n,u-190.,132.+v+64.,1.,.997,0.])
    cam.put('cast_dark',15.,shade,keys,trim=False)
    view0=frames([1986])[1986][132:948]
    shape=[(380,0),(433,0),(424,14),(421,32),(431,44),
       (437,56),(428,63),(408,66),(383,62),(376,55),(380,41),
       (392,31),(390,19)]
    pose_track(cam,'rear_ochre',22.,view0,shape,(407,62),
       {1977:(482,35,.9,0.,.62),1980:(429,48,.96,0.,.83),
        1986:(407,62,1.,0.,1.),1994:(399,63,1.,0.,1.)})
    x,y=coords(355,466)
    glow=np.exp(-((x-226.)/91.)**2-((y-148.)/83.)**2)
    hue=encode([139.,207.,252.],glow*.57)
    cam.put('inside_glow',27.,hue,[[1977,716,132,1.,.97,0.],[1986,696,132,1.,.77,0.],
        [1994,686,132,1.,.77,0.]])
def offset(n,tag):
    pos=keyed(DOT,n)
    anchor=keyed(DOT,2006)
    k=0 if tag=='rail' else 1
    return (pos[k]-anchor[k])*2.
def assemble_side():
    cast=actor_path()
    w=2360
    results={}
    for tag,lo,hi in [('haze',0,591),('rail',534,816)]:
        results[tag]=[np.zeros((hi-lo,w,3),np.float32),np.zeros((hi-lo,w),np.float32),lo,hi]
    for n,img0 in grab(THROUGH,crop=False):
        f,show=view(n,img0,cast)
        x,y=coords()
        # Airborne splinters are lifted from the upper painting en bloc.
        uv=keyed(PALE_RAIL,n)
        ux=keyed(JET_RAIL,n)
        actor=smooth((x-uv[4]*2.+178.)/90.)*smooth((ux[4]*2.+239.-x)/99.)
        shape=actor*smooth((559.-y)/57.)
        show*=1.-.995*shape
        edge=unit((1.-((x-960.)/960.)**2)*2.6)
        for tag,(sum0,weight,lo,hi) in results.items():
            left=223-int(round(float(offset(n,tag))))
            crop=np.s_[:,left:left+1920]
            ratio=show[lo:hi]*(.37+.63*edge[lo:hi])
            ratio*=.87 if n<=1998 else 1.
            if tag=='rail':ratio*=.71+(.82 if n in (2006,2010) else 0.)
            sum0[crop]+=f[lo:hi]*ratio[:,:,None]
            weight[crop]+=ratio
        print('edge',n,flush=True)
    for tag,(sum0,weight,lo,hi) in results.items():
        known=unit(weight*.95)
        image=sum0/np.maximum(.0001,weight[:,:,None])
        painted=wash_through(image,known,8.)
        xx,yy=coords(hi-lo,w)
        xx-=223.
        yy+=lo
        if tag=='haze':
            core=np.exp(-((xx-1230.)/231.)**2-((yy-443.)/136.)**2)
            halo=np.exp(-((xx-1188.)/536.)**2-((yy-393.)/366.)**2)
            sky=P([48.,42.,36.])+core[:,:,None]*P([93.,125.,158.])+halo[:,:,None]*P([38.,54.,48.])
            sky+=field(733,(hi-lo,w),127,84)[:,:,None]*7.5
            sky+=field(81,(hi-lo,w),31,33)[:,:,None]*2.1
            actor=smooth((xx-685.)/163.)*smooth((1569.-xx)/150.)*smooth((574.-yy)/82.)
            strength=unit(actor*.95+(1.-known)*.56)
            strength=blur(strength,10.)
            painted+=(sky-painted)*strength[:,:,None]
        else:
            painted+=(P([23.,21.,20.])-painted)*((1.-known)*.4)[:,:,None]
        save(CASE/(tag+'_panorama.png'),u8(painted))
def side(cam):
    for tag,top,z in [('haze',0,7.),('rail',534,11.)]:
        plate=read(CASE/(tag+'_panorama.png'))
        if tag=='rail':
            x,y=coords(*plate.shape[:2])
            plate=encode(plate,smooth(y/19.))
        keys=[]
        for n in range(1995,2016):keys.append([n,-223.+float(offset(n,tag)),132.+top,1.,1.,0.])
        cam.put('backlit_'+tag,z,plate,keys,trim=False)
    x,y=coords(590,850)
    rays=np.exp(-((x-425.)/204.)**2-((y-405.)/145.)**2)
    glow=encode([164.,203.,226.],rays*.55)
    keys=[]
    for n in range(1995,2016):
        u=keyed(PALE_RAIL,n)
        q=keyed(JET_RAIL,n)
        center=float(u[0]+q[0]+74.)
        keys.append([n,center-425.,132.,1.,.66 if n<2001 else .42,0.])
    cam.put('side_sun',14.,glow,keys,trim=False)
def main():
    if '--play' not in sys.argv:
        survey()
        assemble_side()
    cam=Board()
    court(cam)
    side(cam)
    cam.marked('close_set')
if __name__=='__main__':main()
