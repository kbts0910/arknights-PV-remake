"""Surface deformer for a torn banner, F1222–1325. The mast has its own exposure.

The calibration pass isolates two local cloth materials on sparse poses.
The animation pass evaluates a ruled mesh independently at every exposure,
warps neighboring material knots in premultiplied UV space, and resolves
the moving crease before the lens and the red burn. Only calibration needs
the source movie. Edit wind.json and run with --animate to change the sail.
"""
from board import *
from Studio.layers import draw,textures
import argparse
import bisect
from weave import match_warp

CELLS=BASE/'material'
CELLS.mkdir(exist_ok=True)
CUT=400
H=816
W=1920-CUT
# Envelopes use camera coordinates. The cloth study has no camera background.
def ease(a,b,t):
    return a+(b-a)*t
def curve(x,coords):
    pts=np.asarray(coords,dtype='float32')
    return np.interp(x,pts[:,0],pts[:,1]).astype('float32')
def spread(m,r):
    return c.dilate(m,np.ones((r*2+1,r*2+1),np.uint8))
def reduce(m,r):
    return c.erode(m,np.ones((r*2+1,r*2+1),np.uint8))
def wind():
    return json.loads((BASE/'wind.json').read_text(encoding='utf8'))
def sampled(settings,group,n):
    rows=settings[group]
    return hermite({int(row[0]):row[1:] for row in rows},n)
def knot_values(n):
    return hermite(PINS,n).astype('float32')

class Pose:
    # Coordinates of two touching but independently movable sheets.
    def __init__(self,n,settings=None):
        self.n=n
        v=knot_values(n)
        self.level=float(n-1222.)/103.
        self.crest=hermite(CREST,n)
        self.pole,self.slope,self.knot,self.notch,self.rise,self.ridge=v[:6]
        self.slope*=.001
        self.top=v[6:11].copy()
        self.base=v[11:16].copy()
        self.head=float(hermite(HEAD,n))
        self.start=float(self.pole+np.interp(n,[1222,1240,1272,1299,1318],[23.,24.,25.,24.,24.]))
        self.kx=float(self.pole+self.slope*self.knot)
        self.bx=float(self.kx+np.interp(n,[1222,1238,1251,1270,1288,1305,1325],[52.,48.,48.,45.,45.,36.,33.]))
        self.by=float(self.knot-16.)
        self.lift=0.
        self.twist=0.
        self.gain=0.
        self.phase=0.
        self.gather=0.
        self.puff=0.
        if settings is not None:
            self.gain=float(settings['wind_gain'])
            self.phase=float(settings['phase_rad'])+self.n*float(settings['frequency_rad_frame'])
            dx,dy,fold=sampled(settings,'fold_xy',n)
            self.notch+=dx
            self.rise+=dy
            self.ridge+=fold
            self.lift,self.twist,self.puff=sampled(settings,'tail',n)
            slide=np.asarray([.0,.08,.31,.66,1.],np.float32)
            self.top+=slide*(self.lift-self.twist*.68)
            self.base+=slide*(self.lift+self.twist)
            self.gather=sampled(settings,'seam',n)[0]
            self.bx+=self.gather
    def outline(self,front):
        # Tension runs from the upper fastening through a moving notch.
        a=self.start
        b=self.bx
        d=self.notch
        if front:
            top=[(a,0),(a+(932.-a)*.38,self.ridge*.35),(932.,self.ridge),
                 (932.+(d-932.)*.51,self.ridge+.53*(self.rise-self.ridge)),(d,self.rise)]
            lower=[(a,0),(a+.22*(b-a),self.by*.209),(a+.56*(b-a),self.by*.546),
                (a+.87*(b-a),self.by*.864),(b,self.by),
                (b+(d-b)*.19,self.by-15.),
                (b+(d-b)*.43,ease(self.by,self.rise,.43)),
                (b+(d-b)*.69,ease(self.by,self.rise,.69)-3.),
                (d,self.rise)]
        else:
            top=[(a,0.)]
            if self.head>a+7.:top.append((self.head,0.))
            top+=[(u,t) for u,t in zip([800.,1100.,1400.,1700.,1920.],self.top)]
            lower=[(a,0.),(a+(932.-a)*.48,.6*self.ridge+25.),(932.,self.ridge+90.),
                   (d-97.,self.rise+56.),(d-58.,self.rise+40.)]
            lower+=[(u,t) for u,t in zip([1310.,1450.,1600.,1750.,1920.],self.base)]
        return top,lower
    def maps(self,source,front):
        # Low-resolution vertex mesh, later bicubically subdivided. Coordinates
        # remain in camera space, avoiding any rigid translation of the texture.
        h,w=92,180
        y,x=np.indices((h,w),dtype=np.float32)
        full=953 if front else W
        x=CUT+(x+.5)*(full/w)-.5
        y=(y+.5)*(H/h)-.5
        if front:
            nodes=[(self.start,source.start),(self.bx,source.bx),(self.notch,source.notch),
                   (1450.,1450.)]
            surf=unit((x-self.start)/(self.notch-self.start))
        else:
            nodes=[(self.start,source.start),(self.crest[0],source.crest[0]),
                   (self.crest[2],source.crest[2]),(1920.,1920.)]
            surf=unit((x-self.start)/(1920.-self.start))
        dx=curve(x,nodes)
        dx=np.where(x<=self.start,x+source.start-self.start,dx)
        a,b=self.outline(front)
        low=curve(x,a)
        high=curve(x,b)
        frac=unit((y-low)/np.maximum(high-low,7.))
        t=frac
        free=np.sin(np.pi*surf)
        inside=np.sin(np.pi*frac)
        wave=np.sin(self.phase-11.8*surf+frac*.767)
        shoulder=np.cos(self.phase*.68-8.*surf-frac*1.53)
        if front:
            sway=free*inside*(3.7*self.gain*wave+self.puff*.45)
            dx=dx+sway*.53
            crest=free*inside*(2.*self.gain*shoulder+self.puff*.37)
        else:
            sway=surf*(3.85*self.gain*wave+self.puff*inside)
            dx=dx+(2.5*shoulder*self.gain+1.6*self.twist*inside)*surf
            crest=surf*(4.1*inside*self.gain*shoulder)
        c1,c2=source.outline(front)
        low_src=curve(dx,c1)
        high_src=curve(dx,c2)
        dy=y+ease(low_src-low,high_src-high,t)+sway+crest
        if not front:
            # Pin two points on the exposed design while cloth levels move
            # independently. The remainder of the crease is free to travel.
            for idx in [0,2]:
                cx,cy=self.crest[idx:idx+2]
                px,py=source.crest[idx:idx+2]
                t1,t2=curve(cx,a),curve(cx,b)
                z=unit((cy-t1)/max(1.,float(t2-t1)))
                my=cy+ease(curve(px,c1)-t1,curve(px,c2)-t2,z)
                adjust=float(np.clip(py-my,-12.,12.))
                pin=np.exp(-np.square((x-cx)/122.)-np.square((y-cy)/77.))
                dy+=pin*adjust
        # Reproject the lower selvage without extending the crop at screen edges.
        dx=c.resize(np.float32(dx-CUT),(full,H),interpolation=c.INTER_CUBIC)
        dy=c.resize(np.float32(dy),(full,H),interpolation=c.INTER_CUBIC)
        return dx,dy

def type_holdout(scene,n):
    image=np.zeros((H,1920,3),np.uint8)
    for layer,state in scene.byframe.get(n,[]):
        if layer['name'].startswith(('corner','lead_corner','lead_back','lead_glow','last_dust','echo_procession','shadow_')):continue
        im=textures.get(layer['file']).copy()
        im[:,:,:3]=255
        draw(image,im,state,132)
    return image[:,CUT:,0].astype(np.float32)/255.
def clean_study(im,n,type_mask):
    # Remove lettering and the white gesture crossing the cloth before
    # any material is unwrapped. No text is attached to a moving fabric UV.
    src=im[:,CUT:].copy()
    b,g,r=c.split(src.astype(np.float32))
    y,x=np.indices(g.shape,np.float32)
    x+=CUT
    mask=type_mask>.19
    if n<1237:
        mask|=(y>368.)&(x<1150.)&(g>132.)
    elif n<1289:
        arc=(x<806.)&(y<288.)&(g>121.)
        white=(x<1100.)&(y>338.)&(y<528.)&(g>133.)
        mask|=arc|white
    else:
        # Palette close to the large grey lettering, including fine edges.
        ghost=((y<311.)&(x>816.)&(x<1285.))|((y>565.)&(x<1650.))
        neutral=(np.abs(b-69.)<9.5)&(np.abs(g-59.)<8.5)&(np.abs(r-59.)<9.5)
        mask|=ghost&neutral
        mask|=(x<1026.)&(y>318.)&(y<695.)&(g>165.)
    ir=spread(mask.astype(np.uint8),3).astype(np.uint8)
    # Large printed areas are repaired at low frequency. Re-introduce
    # warp/weft modulation only within those fills.
    texture=c.inpaint(src,ir,3,c.INPAINT_TELEA).astype(np.float32)
    fill=blur(ir.astype(np.float32),1.6)
    needle=field(602,(H,W))*.72+field(632,(H,W),2)*.39
    warp=np.cos(x*1.62+y*.73)*2.74+np.sin(y*1.39-x*.74)*1.81+needle*1.67
    mix=fill*smooth((texture[:,:,2]-18.)/56.)*smooth((texture[:,:,1]+texture[:,:,0]-12.)/62.)
    texture+=warp[:,:,None]*mix[:,:,None]
    if 1237<=n<=1288:
        # The narrow meteor tail slides over the weave. Cover its faint
        # dark halo with intact fibres farther up the same cloth, keeping
        # the surrounding hand-cut edge.
        anchor=np.float32(np.interp(n,[1237,1258,1278,1288],[32.,15.,0.,-8.]))
        vy=curve(x[0],[(596,205),(639,219),(675,223),(703,220),(740,208),(769,188),(794,167)])[None,:]+anchor
        band=smooth((15.-abs(y-vy))/7.)*smooth((x-591.)/28.)*smooth((809.-x)/22.)
        donor=c.remap(texture,x-CUT-10.,y-23.,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
        texture=ease(texture,donor,band[:,:,None])
    if n>=1289:
        # Sweep along the slope of the crest to close narrow gaps in its
        # design under the eight vertical strokes of the large grey type.
        region=smooth((x-800.)/38.)*smooth((1280.-x)/44.)*smooth((333.-y)/58.)
        alpha=blur(spread((type_mask>.09).astype(np.float32),3),1.67)*region
        rx=x-CUT
        accum=np.zeros_like(texture)
        hits=np.zeros_like(x)
        incline=np.float32(np.interp(n,[1289,1299,1307,1315,1325],[.38,.411,.478,.58,.62]))
        for step in (-19.,19.,-31.,31.):
            m=c.remap(texture,rx+step,y+step*incline,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
            a0=c.remap(alpha,rx+step,y+step*incline,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
            valid=(1.-a0)**2*(1. if abs(step)<22. else .52)
            hits+=valid
            accum+=m*valid[:,:,None]
        tint=accum/np.maximum(.1,hits[:,:,None])
        texture=ease(texture,tint,(alpha*unit(hits)*.72)[:,:,None])
    return texture

def valley(pose,img,width):
    # The black turn beneath the overfold follows cloth tension. Measure
    # the centre of the trough on the calibrated material and cut both
    # plates at this seam, leaving 11 px of overlap for animation.
    top,_=pose.outline(True)
    xx=np.arange(width,dtype=np.float32)+CUT
    middle=curve(xx,top)
    y=np.arange(H,dtype=np.float32)[:,None]
    dist=abs(y-middle[None,:])
    value=blur(img[:,:width,2]*.68+img[:,:width,1]*.32,2.3)
    q=(1.-smooth((value-6.)/38.))*smooth((63.-dist)/32.)
    v=np.sum(q,axis=0)
    row=np.sum(q*y,axis=0)/np.maximum(.1,v)
    reliability=smooth((v-4.)/13.)*(1.-smooth((pose.n-1275.)/12.))
    lower=middle+(row-middle)*reliability
    return blur(lower[None,:],3.4)
def strip(pose,img,front):
    # A single relief sample, constrained by the hand-traced cut and a local
    # pigment test. A luma key preserves the broken warp along the torn edge.
    n=pose.n
    w=953 if front else W
    h=H
    top,base=pose.outline(front)
    mat=poly((h,w),np.array(top+base[::-1])-[CUT,0])
    y,x=np.indices((h,w),np.float32)
    x+=CUT
    hue=img[:,:w].copy()
    b,g,r=c.split(hue)
    heat=np.maximum(r-b,r-g)
    mast=pose.pole+pose.slope*y
    sel=smooth((x-mast-13.)/6.)
    miny=curve(x[0],top)[None,:]
    maxy=curve(x[0],base)[None,:]
    joint=valley(pose,img,w)
    if front:
        red=smooth((heat-5.)/18.)*smooth((r-19.)/29.)
        inside=blur(reduce(mat,7),2.)
        extended=blur(spread(mat,32),5.75)
        cloth=np.maximum(inside,red*extended)
        # Do not let the overfold carry a stripe of the arm of the mast.
        offset=pose.bx-pose.kx+4.
        front_edge=mast+20.+(offset-20.)*unit(y/pose.knot)
        hard=smooth((x-front_edge+21.)/14.)
        wing=1.-smooth((x-pose.notch+6.-field(611,(h,w),7)*2.)/23.)
        cloth*=hard*wing
        cloth*=smooth((y-joint+5.)/6.)
        if n<1297:cloth*=1.-smooth((front_edge+18.-x)/16.)*(1.-red)
        if n<1289:
            cloth*=1.-smooth((miny-y-17.)/11.)
        else:
            cloth*=1.-smooth((miny-y-10.)/11.)
    else:
        # The fold goes in front of the dark interior. Its tiny perforations,
        # the white emblem and its ink-red rips require different thresholds.
        red=smooth((heat-3.45)/16.)*smooth((r-8.)/22.)
        shadow=smooth((12.-g)/9.)*smooth((19.-b)/14.)
        marking=smooth((b-55.)/32.)*smooth((g-46.)/25.)*smooth((1712.-x)/73.)
        inside=blur(reduce(mat,10),3.8)
        over=blur(spread(mat,25),4.)
        alpha=np.maximum(red,np.maximum(shadow*.91,marking))
        cloth=np.maximum(inside,alpha*over)
        # The rear cloth extends under the front panel for a short span.
        # At the notch the hidden flap rolls back into the visible torn tip.
        cloth*=1.-smooth((y-joint-9.)/9.)*smooth((pose.notch-85.-x)/88.)
        # Remove detached silver from beneath the moving tip. The white
        # design travels with the upper flap. Snow and the diagonal rail
        # belong to the far plane and must remain behind this relief.
        shelf=float(np.interp(n,[1231,1256,1264,1268,1288,1297,1303],
                              [700.,668.,631.,570.,532.,490.,420.]))
        sx=float(np.interp(n,[1231,1256,1268,1288,1300],[1591.,1552.,1512.,1470.,1491.]))
        outer=np.maximum(smooth((x-1640.)/24.)*smooth((y-451.)/47.),
                         smooth((x-sx)/36.)*smooth((y-shelf)/35.))
        snow=outer*smooth((b-r-2.)/5.)*smooth((g-20.)/16.)
        cloth*=1.-snow
        cloth*=smooth((y-miny+16.)/9.)
        cloth*=1.-smooth((y-maxy-17.)/15.)
        # Very dark active right sky must not be pulled into the grille of
        # the far edge. Preserve engraved apices of the design selectively.
        outer=(1.-smooth((y-miny+7.)/11.))*smooth((x-1220.)/226.)
        cloth*=1.-outer*(1.-np.maximum(marking,red))
        cloth*=1.-smooth((y-maxy-7.)/20.)*smooth((b-51.)/20.)
    cloth*=sel
    # Thin inpainted letters must not become broad marks in the ember.
    if n>=1321:cloth*=smooth((np.maximum(g,b)-10.)/17.)
    if n>=1297:
        # The red wash is a separate plane. Recover only the fabric
        # remaining above its measured saturation at this material knot.
        dry=np.maximum(.72*g+.28*b,np.abs(r-44.)*.55)
        matte=smooth((dry-3.6)/9.)
        retain=1.-smooth((n-1297.)/5.)
        cloth*=np.maximum(matte,retain)
    # A cool base colour compensates the compressed red channel in shadows.
    grain=field(253,(h,w),2)*.54+field(703,(h,w))*.86
    hue+=grain[:,:,None]*smooth((g-3.)/31.)[:,:,None]
    return encode(hue,cloth)
def fill_print(n,piece,front):
    # Restore the patch under the serif HERE from an earlier clean exposure
    # of the same fabric in local coordinates. Only the non-visible fibres
    # are replaced. Nothing from the type plate is baked into the seam.
    if n<1265 or n>1288:return piece
    art=read(CELLS/('seam_1264.png' if front else 'fly_1264.png'))
    to=Pose(n)
    dx,dy=to.maps(Pose(1264),front)
    bound=c.remap(premul(art),dx,dy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    y,x=np.indices(piece.shape[:2],dtype=np.float32)
    x+=CUT
    delta=float(np.interp(n,[1265,1270,1275,1281,1285,1288],[-31,-5,2,-1,11,33]))
    area=smooth((x-809.)/38.)*smooth((1084.-x)/36.)
    area*=smooth((y-delta-340.)/39.)*smooth((516.+delta-y)/47.)
    cloud=1.+np.float32(.058*np.sin((n-1265.)*.26))
    bound[:,:,:3]*=cloud
    blended=ease(premul(piece),bound,area[:,:,None])
    return straight(blended)
def calibrate():
    scene=Scene(['S03/flag/type_matte.json'])
    for n,frame in grab(STUDIES,crop=False):
        crop=frame[132:948]
        holdout=type_holdout(scene,n)
        ref=clean_study(crop,n,holdout)
        for front,label in [(False,'fly'),(True,'seam')]:
            if front and n<1237:continue
            piece=fill_print(n,strip(Pose(n),ref,front),front)
            save(CELLS/f'{label}_{n}.png',piece)
        print('studied',n,flush=True)

@lru_cache(6)
def swatch(n,front):
    name='seam' if front else 'fly'
    f=read(CELLS/f'{name}_{n}.png')
    assert f is not None,(n,front)
    return premul(f)
def pair(times,t):
    i=bisect.bisect_right(times,t)
    if i<1:return times[0],times[0],0.
    if i>=len(times):return times[-1],times[-1],0.
    a,b=times[i-1],times[i]
    return a,b,float((t-a)/(b-a))
def paint(target,settings,front):
    n=target.n
    available=STUDIES[1:] if front else STUDIES
    a,b,u=pair(available,n)
    def draw_swatch(stamp):
        dx,dy=target.maps(Pose(stamp),front)
        return c.remap(swatch(stamp,front),dx,dy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    m=draw_swatch(a)
    if u>.0001:
        other=draw_swatch(b)
        # Match rolled paint at subcell scale only before the burn.
        value=float(settings.get('fold_registration' if front else 'crest_registration',.82))
        value*=float(np.interp(n,[1222,1305,1318],[1.,1.,0.]))
        m=match_warp(m,other,u,value)
    h,w=m.shape[:2]
    yy,xx=np.indices((h,w),np.float32)
    xx+=CUT
    left=unit((xx-target.start)/(target.notch-target.start))
    coords=unit((xx-target.start)/(1920.-target.start))
    q=(.7*coords+.3*left) if front else coords
    # Subtle light on the independently animated wave normal, and a broken
    # weave in the highlights. This never changes the density of red ground.
    tension=np.sin(q*np.pi)*target.gain
    phase=target.phase-q*8.3+yy*.0036
    brightness=1.+tension*(.018*np.sin(phase)+.009*np.cos(phase*.61))
    if front and n<1237:
        brightness*=float(np.interp(n,[1222,1227,1234,1237],[.98,1.02,.96,1.]))
    brightness*=float(settings['front_exposure' if front else 'rear_exposure'])
    m[:,:,:3]*=np.float32(brightness[:,:,None])
    # Reweave the finest visible fibres in moving material coordinates.
    # The dark and light bands cross on a slant, with the two observed
    # spatial frequencies. Keep the dissolved edge soft and transparent.
    if 1231<=n<=1317:
        center_x=target.bx if front else target.crest[0]
        center_y=target.by if front else target.crest[1]
        u=xx-center_x
        v=yy-center_y
        arc=3.65*np.sin(.021*u-.009*v+target.phase)
        warp=np.sin(-1.103*u+.717*v+arc)
        weft=np.sin(.59*u+.962*v+.49*arc)
        weave=(warp*3.35+weft*2.61+warp*weft*1.73)
        amount=(1.18 if front else .81)*float(settings.get('weave_depth',1.))
        relief=smooth((m[:,:,3]-211.)/41.)*smooth((m[:,:,1]-5.)/31.)
        detail=m[:,:,:3]-blur(m[:,:,:3],.84)
        m[:,:,:3]+=np.float32(amount*relief[:,:,None])*(detail*.93+weave[:,:,None])
    sigma=PULL.get(n,0.)
    if sigma:m=blur(m,sigma)
    return straight(m)

def lining(target):
    # Behind the pale design, a red lining hides the snow as the cloth
    # absorbs the transition. The cut is controlled by the moving fly.
    x0=1100
    sh=(H,1920-x0)
    y,x=np.indices(sh,np.float32)
    x+=x0
    t=target.n
    # Leftmost 380 px remain tucked under the mast-facing fold.
    # Each row is the upper edge at x=1300, 1600, then the upper point,
    # the inside of the rip and the lower outer point. The final samples
    # describe the bottom edge travelling back toward the mast.
    control={
       1298:[205,362,1911,469,1863,537,1913,782,737,683,669,655],
       1303:[240,398,1861,506,1818,587,1896,784,712,690,660,643],
       1306:[285,435,1821,551,1784,632,1891,772,725,700,670,647],
       1309:[333,503,1770,617,1761,643,1901,751,719,695,665,650],
       1311:[353,543,1782,653,1782,660,1901,743,723,704,675,663],
       1314:[353,528,1784,641,1784,645,1906,734,722,699,684,670],
       1316:[354,511,1775,626,1775,629,1909,710,726,702,674,666],
       1318:[355,503,1775,612,1775,617,1910,683,729,712,679,663]}
    y1,y2,x3,y3,x4,y4,x5,y5,y6,y7,y8,y9=hermite(control,t)
    # Retain fibre irregularity along the conspicuous diagonal silhouette.
    pts=[(1120,142),(1300,y1),(1600,y2),(x3,y3),(x4,y4)]
    profile=smooth((1309.-t)/3.)
    if profile>0:
        pts.extend([(x4+24.*profile,y4-6.*profile),(x4+25.*profile,y4+38.*profile),
                    (x4+33.*profile,y4+86.*profile)])
    pts.extend([(x5,y5),(x5-46,y5-21.),(1760,y6),(1610,y7),(1510,y8),(1320,y9),(1145,566)])
    pts=np.asarray(pts,dtype='float32')
    pts[:,1]+=unit((pts[:,0]-1220.)/680.)*(target.lift+target.twist*np.where(pts[:,1]>637.,1.,-.68))
    alpha=poly(sh,pts-[x0,0])
    grain=field(496,sh,12)*1.5+field(526,sh,3)*.72+field(894,sh)*.55
    a=c.remap(alpha,x-x0,y+grain,c.INTER_LINEAR)
    a*=smooth((x-1150.)/122.)*smooth((t-1297.)/4.)
    return encode(RED,a)
def animate(selected=None):
    params=wind()
    deck=Board()
    for n in range(START,1326):
        if n in HOLDS or (selected is not None and n not in selected):continue
        target=Pose(n,params)
        label_prefix='trial_' if selected is not None else ''
        if 1298<=n<=1318:deck.unique(label_prefix+'silk_lining',33,n,lining(target),1100)
        for front,z,label in [(False,34,'fly'),(True,37,'overfold')]:
            art=paint(target,params,front)
            if not art[:,:,3].any():continue
            deck.unique(label_prefix+label,z,n,art,CUT)
        if n%4==0:print('sewn',n,flush=True)
    deck.marked('cloth' if selected is None else 'pencil')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--calibrate',action='store_true')
    parser.add_argument('--animate',action='store_true')
    parser.add_argument('--pencil',type=int,nargs='+')
    args=parser.parse_args()
    all_steps=not(args.calibrate or args.animate or args.pencil)
    if all_steps or args.calibrate:calibrate()
    if all_steps or args.animate or args.pencil:animate(args.pencil)
