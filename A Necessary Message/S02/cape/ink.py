"""Brush passes and opacity models. Colours are BGR throughout, saved as straight RGBA."""
import numpy as np
import cv2 as cv
from poses import EDGE,FOLD,SLIT,LOCK,GUST

PAPER=np.array([223.4,222.8,222.7],np.float32)
# Body pigment strength on individual held exposures. This is the upper
# bound of local saturation, not a uniform cross-dissolve to white.
WET={556:1.,559:1.,563:.990,565:.930,568:.820,571:.750,
     574:.681,577:.597,581:.430,584:.332,587:.25,590:.136}
# Registered to the fork of the tree at F499. Relative travel and descent
# are tracked independently of the truck on the paper panorama.
TRUNK={
  502:(-6,2),506:(-12,4),509:(-16,6),512:(-22,10),515:(-29,12),
  518:(-32,11),521:(-35,13),524:(-41,15),527:(-48,20),531:(-51,20),
  534:(-57,25),537:(-60,23),540:(-66,24),543:(-70,25),546:(-74,27),
  549:(-80,28),552:(-86,31),556:(-89,33),559:(-96,34),563:(-98,37),
  565:(-105,39),568:(-109,41),571:(-111,41),574:(-118,44),577:(-121,44)}
def clip(x):
    return np.clip(x,0.,1.)
def smooth(x):
    x=clip(x)
    return x*x*(3.-2.*x)
def byte(m):
    return np.clip(m+.5,0,255).astype(np.uint8)
def rgba(c,a):
    f=byte(np.dstack((c,clip(a)*255.)))
    f[f[:,:,3]<=1]=0
    return f
def soft(m,s):
    return cv.GaussianBlur(m,(0,0),s)
def field(seed,shape,size=1,ys=None):
    h,w=shape
    v=np.random.default_rng(seed).standard_normal((max(2,h//(ys or size)),max(2,w//size)),dtype='float32')
    return cv.resize(v,(w,h),interpolation=cv.INTER_CUBIC)
def polygon(shape,poly):
    canvas=np.zeros(shape,np.uint8)
    for p in poly:
        cv.fillPoly(canvas,[np.rint(p).astype(np.int32)],255,lineType=cv.LINE_AA)
    return canvas.astype(np.float32)/255.
def surround(m,r):
    return cv.dilate(m,np.ones((r*2+1,r*2+1),np.uint8))
def ruled(pts,x):
    p=np.float32(pts)
    return np.interp(x,p[:,0],p[:,1]).astype(np.float32)
def stroke(shape,points):
    # Catmull-Rom path with continuous brush pressure in the third coordinate.
    p=np.float32([points[0]]+list(points)+[points[-1]])
    canvas=np.zeros(shape,np.uint8)
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        count=max(3,int(np.linalg.norm(c[:2]-b[:2])*.75))
        t=np.linspace(0,1,count)[:,None]
        segment=(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)*.5
        for x,y,r in np.rint(segment).astype(int):
            cv.circle(canvas,(x,y),max(1,r),255,-1,lineType=cv.LINE_AA)
    return canvas.astype(np.float32)/255.
def paper(seed,w=1960,h=560):
    y,x=np.indices((h,w),dtype=np.float32)
    cloud=field(seed,(h,w),75)
    stain=field(seed*2,(h,w),33)
    rough=field(seed*3,(h,w),3,2)
    speck=field(seed*5,(h,w))
    grain=cv.GaussianBlur(speck,(21,3),3.8,sigmaY=.58)
    score=field(seed*7,(h,w),10,2)
    fine=221.7+cloud*1.65+stain*.85+rough*2.03+speck*2.78+grain*3.75+score*.59
    fine-=np.maximum(0,speck-3.08)*57
    fine+=np.maximum(0,-speck-3.20)*25
    # Loose deckle edges and the faint near-vertical cut carried by a second sheet.
    left=x-31.+(y-127.)*(.091 if seed%2 else -.041)+stain*.42
    right=x-(w-24)+(y-425)*.083+cloud*.56
    fine-=(14.-rough*.8)*(np.exp(-np.square(left/4.9))+np.exp(-np.square(right/5.1)))
    fine+=4.9*(np.exp(-np.square((left+5.1)/4.5))+np.exp(-np.square((right-7.1)/4.8)))
    fine-=1.6*smooth((y-356.)/230.)+2.0*smooth((260.-x)/223.)+(seed%3-1)*.51
    return rgba(np.repeat(fine[:,:,None],3,axis=2),np.ones_like(x))
def pressure(src,sel,seed,dark=22.,blue=9.,floor=7.2,boost=1.0):
    # Local green-channel pressure on an independent pigment and fibre surface.
    y,x=np.indices(sel.shape,dtype=np.float32)
    v=src[:,:,1].astype(np.float32)
    coarse=field(seed+33,sel.shape,11)
    grain=field(seed,sel.shape,2)
    fibre=field(seed+17,sel.shape)
    delta=np.maximum(0.,223.-v)
    wet=soft(delta,1.65)
    loss=delta*np.maximum(smooth((delta-floor)/8.),smooth((wet-floor)/9.))
    q=cv.remap(loss,x+coarse*.095,y+grain*.09,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    tint=dark+coarse*2.8+grain*2.2+fibre*1.7
    density=q*(boost+.028*grain+.046*fibre)/(223.-tint)
    return rgba(np.dstack((tint+blue,tint,tint-blue*.31)),sel*clip(density))
# Crossover windows occupy their own pressure plate. A small independent
# underpainting spans each occlusion to stop the moving lock from carrying a
# piece of the fan into the next exposure when animated away from the gust.
CROSSING={
    502:[(180,126),(235,126),(328,155),(342,211),(305,288),(250,292),(196,220)],
    518:[(108,0),(207,0),(204,146),(145,145),(112,57)],
    521:[(78,-20),(206,-14),(209,139),(182,168),(113,150),(88,70)],
    524:[(225,181),(338,146),(397,158),(420,224),(420,348),(351,343),(280,277)],
    543:[(230,221),(347,148),(423,224),(430,324),(379,358),(311,283)],
    552:[(177,79),(278,79),(356,135),(376,204),(336,258),(262,213)]}
def under_lock(n,shape):
    # Fine bristles on the hidden section of a strand. Offsets follow the
    # path normal so the hair still reads when the wash is peeled away.
    ctl=np.float32(LOCK[n])
    tangent=np.gradient(ctl[:,:2],axis=0)
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1)[:,None],.1)
    normal=tangent[:,(1,0)]*np.array([-1.,1.],dtype=np.float32)
    flow=np.zeros(shape,np.float32)
    for offset,width,ink in [(-.79,.055,.33),(-.38,.10,.57),(.04,.12,.46),(.47,.066,.35),(.85,.045,.32)]:
        pts=np.column_stack((ctl[:,:2]+normal*(ctl[:,2:]*offset),ctl[:,2:]*width))
        flow=np.maximum(flow,ink*soft(stroke(shape,list(pts)),.73))
    return clip(flow*(1.+.073*field(n*69,shape,3)))
def crossing(n,sh):
    if n not in CROSSING:return np.zeros(sh,np.float32)
    return soft(polygon(sh,[CROSSING[n]]),4.1)
def tail_bend(src,dx,dy):
    # Editable tip motion about a fixed attachment, independent of the wash.
    if not (dx or dy):return src
    h,w=src.shape[:2]
    y,x=np.indices((h,w),dtype='float32')
    t=smooth((y-39.)/466.)
    p=src.astype(np.float32)
    p[:,:,:3]*=p[:,:,3:]/255.
    dst=cv.remap(p,x-t*dx,y-t*dy,cv.INTER_CUBIC)
    dst[:,:,:3]*=255./np.maximum(dst[:,:,3:],.001)
    dst[dst[:,:,3]<=1.]=0
    return byte(dst)

def fray(n,src):
    # Lock reserve excludes the transient swipes, even where the tip curls
    # back into the wake of a dry brush. All coordinates are local to x=900.
    sh=src.shape[:2]
    L=src[:,:,1].astype(np.float32)
    raw=stroke(sh,LOCK[n])
    grain=field(n*91,sh,2)
    fringe=clip(soft(surround(raw,5),3.1)+grain*.018)
    fringe*=soft(surround(raw,11),2.)
    wet=soft(raw,2.7)
    authority=np.maximum(wet,fringe*.94)
    # Brush tip gets sparse without leaving a halo of photocopied paper.
    fine=clip((217.-L)/25.)
    core=clip((188.-L)/58.)
    beta=authority*np.maximum(core,wet*fine)
    bristle=pressure(src,authority*clip(fine+core*.15),n*11,29.,12.,10.,1.03)
    gusts=np.zeros(sh,dtype='float32')
    if n in GUST:
        margin=soft(surround(polygon(sh,GUST[n]),5),4.5)
        gusts=margin*(1.-smooth((beta-.2)/.62))
    if n in CROSSING:
        crossed=crossing(n,sh)
        ink=under_lock(n,sh)
        a=bristle[:,:,3].astype(np.float32)/255.
        # Let true dry gaps through the overpaint. The reduced pressure on
        # the hidden hair is a deliberate holdout, with its own silhouette.
        tip=clip((216.-L)/85.)
        underlying=ink*(.14+.23*tip)
        bristle[:,:,3]=byte((a+(underlying-a)*crossed)*255.)
        bristle[:,:,:3][(a==0)&(bristle[:,:,3]>0)]=[49,36,32]
        gusts=np.maximum(gusts,crossed*margin)
    return bristle,gusts,authority

def cloth(n,src,lock):
    # The lower aperture is an explicit spline study. Its shape doubles back
    # to form the flying mantle. The right hand seam obeys a different path.
    h,w=src.shape[:2]
    y,x=np.indices((h,w),dtype='float32')
    edge=ruled(EDGE[n],y[:,0])[:,None]+900.
    silhouette=polygon((h,w),[np.float32(SLIT[n]+[(625,0),(625,280),(0,280)])*2.])
    valid=soft(surround(silhouette,26),6.3)
    coarse=field(917+n,(h,w),13)
    paper=field(772+n,(h,w),3)
    grain=field(145+n,(h,w))
    right=smooth((edge+21.-x+1.05*coarse)/16.)
    shape=valid*right
    # Keep the lock detachable in front of the shoulder. At its attachment
    # use the existing fabric below the leading stroke as the underpainting.
    wgt=np.zeros((h,w),np.float32)
    wgt[:,900:]=lock[:,:w-900]
    shape*=1.-wgt*smooth((x-edge+6.)/19.)
    # The torn brush tip prints darker than the smooth paper. Near the
    # silhouette only admit the relevant deep blue and ochre brush marks.
    orig=src.astype(np.float32)
    G=orig[:,:,1]
    loss=np.maximum(0.,PAPER[1]-G)
    dye=np.maximum(np.zeros_like(G),orig[:,:,0]-G)
    note=np.maximum(0.,orig[:,:,2]-G)
    color=clip((dye+note-1.)/4.)
    inside=soft(silhouette,4.2)*smooth((edge+5.-x)/9.)
    # Avoid pinning pieces of the tree onto the moving lower edge.
    tree=1. if n not in TRUNK else (1.-smooth((345.+TRUNK[n][0]-x)/81.)*smooth((y-209.)/80.))
    dry=clip((loss-12.)/56.)*np.maximum(tree,np.maximum(color,smooth((loss-135.)/36.)))
    spines=np.maximum(inside*.98,np.maximum(dry,color*clip((loss-9.)/45.)))
    fade=WET.get(n,1.)
    absorb=clip((loss-3.5)/(132.*fade))
    remove=smooth((loss-6.7)/13.) if n<577 else smooth((loss-3.5)/10.9)
    # Repaint separated ink with very slight fibre breakup on highlights.
    atom=np.maximum(absorb,.93*inside*smooth((loss-39.)/48.))*remove
    ink=clip(atom)*clip(spines*1.24)
    pigment=(orig-PAPER)/np.maximum(.055,ink*fade)[:,:,None]+PAPER
    roughness=grain*.79+coarse*.46+paper*.82
    pigment=clip(pigment/255.)*255.
    pigment+=roughness[:,:,None]*clip(pigment[:,:,1:2]/42.+.25)
    pigment[:,:,0]+=.6*clip(ink)
    alpha=ink*shape
    if n in TRUNK:
        # Keep the tree off the wrong side of the air gap. The actual
        # branch underpainting fills this space behind the garment.
        reach=smooth((323.+TRUNK[n][0]-x)/45.)*smooth((y-136.)/65.)
        reach*=1.-smooth((loss-157.)/36.)
        alpha*=1.-reach*(1.-soft(surround(silhouette,6),3.5))
    # Split below the stitched diagonal, and follow the aperture to the
    # left even when the flapping end folds back above the lower hem.
    fold=FOLD[n]
    start=fold[0][0]
    mx,my=fold[-1]
    seam=ruled(np.float32([(0,170),(max(30,start-65),149)]+fold+[(mx+45,my+80),(656,407)])*2.,x[0])[None,:]
    # A midline through the transparent slit prevents the left tuft from
    # being handed to the wrong piece when folds overlap its outer contour.
    a,b=np.array(SLIT[n]).T
    tip_index=np.where(np.diff(a)<0)[0][0]
    lower=ruled(np.float32(SLIT[n][:tip_index+1])*2.,x[0])[None,:]
    near_opening=smooth((a[tip_index]*2.-x+36.)/66.)
    seam=seam+(lower-25.-seam)*near_opening
    divide=smooth((seam+3.1-y+.6*paper+.32*coarse)/6.2)
    # Separate the muted red facing from the charcoal flap so the cut can
    # be recoloured without tinting the neighbouring ink and the sky.
    red=smooth((note-6.)/10.)*smooth((x-869.)/31.)*smooth((393.-y)/60.)*smooth((1075.-x)/48.)
    # Retain a partially charged ink ground during the dissolve and a
    # solid neutral lining behind the stripe on the saturated exposures.
    if fade<1.:red*=.74
    buckle=alpha*red
    base=alpha*(1.-red)/np.maximum(1.-fade*buckle,.0001)
    hidden=smooth((fade*buckle-.987)/.013)
    base=base+(1.-base)*hidden
    lining=pigment.copy()
    lining[:,:,2]=lining[:,:,2]+(lining[:,:,1]-lining[:,:,2])*hidden
    lining[:,:,0]+=hidden*3.4
    flap=base*divide
    hem=base*(1.-divide)/np.maximum(1.-fade*flap,.0001)
    seam_extra=smooth((flap*fade-.989)/.011)*smooth((y-seam+36.)/15.)
    seam_extra*=smooth((x-2.*a[tip_index]+68.)/52.)
    hem+=(1.-hem)*seam_extra
    return rgba(lining,hem),rgba(lining,flap),rgba(pigment,buckle),alpha,shape

def tree_print(n,src,matte):
    # Local dry-brush impressions laid along the tracked trunk and branch.
    h,w=src.shape[:2]
    dx,dy=TRUNK[n]
    y,x=np.indices((h,w),dtype='float32')
    u=x-dx
    t=y-dy
    main=smooth((91.-abs(u-(213.+10.*np.sin(t/45.))))/30.)
    main*=smooth((460.-t)/63.)
    branch=smooth((69.-abs(u-227.+(t-150.)*.98))/23.)*smooth((177.-t)/53.)
    brace=smooth((56.-abs(t-212.+u*.049))/24.)*smooth((197.-u)/33.)
    split=smooth((45.-abs(u-134.-(t-203.)*.73))/16.)*smooth((233.-t)/23.)*smooth((t-94.)/45.)
    twigs=smooth((50.-abs(u-260.-(t-323.)*(-.32)))/26.)*smooth((t-238.)/58.)*smooth((430.-t)/38.)
    form=np.maximum.reduce([main,branch,brace,split,twigs])
    # Remove cloak from tree, including its charcoal grey antialiased edge.
    hit=soft(smooth((matte[:,:w]-.82)/.165),.78)
    protect=1.-hit
    return pressure(src,form*protect,n*101,18.,6.5,6.0,.992)

def wind_print(n,src,span,coat,lock,stain):
    # The whorls lie in front of the knot. Mark footprints are in local
    # coordinates, and carry no paper or hard rectangular clipping edges.
    ncol=coat.shape[1]-900
    reserve=1.-lock*(1.-crossing(n,lock.shape))
    reserve[:,:ncol]*=1.-smooth(coat[:,900:]/.82)
    reserve[:,160:]*=1.-smooth(stain[:,:src.shape[1]-160,3]/96.)
    return pressure(src,span*reserve,n*27,12.,10.,9.5,1.027)
def windfall(n,right,lock,coat,gust):
    # Broken stamps and small flecks below the wash and near the far edge.
    h,w=right.shape[:2]
    y,x=np.indices((h,w),dtype='float32')
    edge=ruled(EDGE[n],y[:,0])[:,None]-140.
    a=smooth((y-377.)/67.)*smooth((x-edge+3.)/21.)*smooth((483.-x)/59.)
    a[:,:360]*=1.-smooth(lock[:,140:]/.78)
    a[:,:360]*=1.-smooth(gust[:,140:]*1.14)
    a[:,:180]*=1.-smooth(coat[:,1040:]/.82)
    b=smooth((x-744.)/62.)*smooth((y-252.)/65.)
    return pressure(right,np.maximum(a,b),n*39,53.,6.,9.1,1.02)
def loose(n,left,alpha):
    # Red streamer comes and goes at the left-hand edge. It sits behind
    # the deep blue hem and in front of the far trunk.
    h,w=left.shape[:2]
    y,x=np.indices((h,w),dtype='float32')
    guide=smooth((212.-x)/70.)*smooth((y-302.)/36.)*smooth((471.-y)/42.)
    R=left[:,:,2].astype(np.float32)
    G=left[:,:,1].astype(np.float32)
    red=soft(surround(smooth((R-G-5.)/13.),4),2.2)
    va=clip((222.-G)/126.)*guide*red
    c=np.dstack((96.+red*3.,93.+red*3.,130.+red*20.))
    return rgba(c,va*(1.-smooth(alpha[:,:w]/.81)))

# Separated edge fans above the flying hem, and the late exposed left mark.
LEFT_FANS={
  512:[(0,254),(78,298),(104,421),(0,438)],
  524:[(0,246),(80,322),(89,440),(0,474)],
  534:[(0,312),(79,363),(95,429),(0,486)],
  546:[(0,355),(42,361),(56,416),(0,435)],
  549:[(0,321),(34,343),(91,415),(0,464)],
  565:[(0,340),(96,392),(98,480),(0,480)],
  574:[(0,400),(71,434),(80,523),(0,520)],
  577:[(99,179),(254,139),(375,41),(427,101),(391,141),(346,197),(226,220)]}
def left_fan(n,src,alpha):
    h,w=src.shape[:2]
    shade=soft(surround(polygon((h,w),[LEFT_FANS[n]]),7),4.2)
    return pressure(src,shade*(1.-smooth(alpha[:,:w]/.76)),n*17,31.,7.,8.9,1.057)
