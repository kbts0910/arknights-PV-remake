"""Editable word, gesture and echo exposures. All track coordinates use y=132."""
from board import *

# Vertical translations sampled with each word in its own registration.
ARC=[32,31,30,29,29,28,27,26,25,25,24,24,23,22,21,20,20,19,18,17,17,16,14,14,13,12,11,10,9,9,8,7,6,6,6,5,4,3,2,2,1,0,-1,-2,-3,-4,-5,-5,-6,-6,-7,-8]
VOID=[-35,-36,-37,22,23,23,23,23,22,22,21,20,20,19,18,17,17,16,15,14,14,13,12,11,10,10,9,8,7,6,6,6,5,4,3,2,2,1,0,-1,-2,-2,-3,-4,-5,-6,-6,-7,-8]
SLIDE=[70,55,44,36,29,24,20,16,13,11,9,7,5,4,3,2,2,1,1,0]
HERE=[-31,-23,-15,-9,-5,-5,-2,1,2,2,2,2,1,0,-1,-1,0,1,3,6,11,17,24,33]
VERSE=[105,72,60,52,45,45,40,35,30,26,23,19,16,13,10,8,5,2,0,-2,-5,-7,-10,-12,-15,-17,-20,-22,-25,-28,-28,-32,-36,-41,-47,-47,-47]
ECHO=[76,45,34,27,22,22,18,15,13,11,8,7,6,4,3,2,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0]
ECHO_RGB=np.float32([69,59,59])
def white(alpha,level=253):
    return encode([level]*3,alpha)
def keys(start,end,x,y,dy,dx=None,opacity=None):
    return [[n,x+(0 if dx is None else indexed(dx,n-start)),y+indexed(dy,n-start),1.,1. if opacity is None else indexed(opacity,n-start),0.] for n in range(start,end+1)]
def carry(p):
    # Fine clipping of the rising word from the preceding exchange.
    y,x=np.indices((16,311),np.float32)
    chance=smooth((13.-y)/9.)*smooth((x+2.)/18.)*smooth((309.-x)/24.)
    tumble=unit((field(783,y.shape)-.48)*.53)*chance*(.53+.27*np.sin(x*.19))
    p.put('last_dust',128,white(tumble,143),box(1222,1235,404,0)[:1]+[[1235,404,-13,1.,.93,0.]])
    for obj in initial(ROOT/'S03/graves/overlay.json'):
        _,x,y,s,a,r=obj['keys'][0]
        name=obj['name']
        if name.startswith('corner'):
            path=box(START,1325,x,y+124,a,s,r)
        else:
            path=[[n,x,y+124-(n-1221),s,a,r] for n in [1222,1236]]
            if name in ('GroundOnThe','GroundWhite','GroundEcho','GroundSpark'):
                img=read(ROOT/obj['file'])
                alpha=img[:,:,3].astype(np.float32)/255.
                grain=field(len(name)*101,alpha.shape)
                if name=='GroundSpark':
                    halo=clip_pct(blur(alpha,5.8)*(.37+.35*grain))
                    halo*=1.-smooth((np.arange(len(halo))[:,None]-452.)/18.)
                else:
                    # A mottled cool impression remains under the serif
                    # strokes even where they pass over the red cloth.
                    guard=blur(c.dilate(alpha,np.ones((15,15),np.uint8)),3.8)
                    tone=[49.,43.,43.] if name!='GroundOnThe' else [29.,24.,23.]
                    p.put('lead_back_'+name,126,encode(tone,guard*.81),path)
                    halo=clip_pct(blur(alpha,4.7)*(.30+.85*grain))
                p.put('lead_glow_'+name,127,white(halo),path)
        p.put('lead_'+name,obj['z'],obj['file'],path)
def clip_pct(m):
    return unit(m-.005)
def stars(p,f):
    loc=f[1237][:505,:815,1].astype(np.float32)
    y,x=np.indices(loc.shape,dtype=np.float32)
    no_pole=smooth((498.+.545*y-x)/26.)
    # The narrow arc crossing the mast is a drawn curve on top of the burst.
    light=unit((loc-31.)/224.)*smooth((loc-38.)/29.)*no_pole
    light*=smooth((487.-y)/28.)*smooth((630.-x)/21.)
    light+=.035*blur(light,4.)
    arc=np.zeros(loc.shape,np.uint8)

    # Joined open cubic Beziers, with the actual high point pinned to the shaft.
    t=np.linspace(0.,1.,121)[:,None]
    def bez(a,b,d,e):
        return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*d+t**3*e
    line=bez(np.float32([545,217]),np.float32([651,273]),np.float32([738,262]),np.float32([786,204]))
    c.polylines(arc,[np.int32(np.rint(line))],False,255,1,c.LINE_AA)
    c.circle(arc,(786,204),3,239,-1,c.LINE_AA)
    light*=1.-smooth((x-545.)/23.)*smooth((254.-y)/14.)
    bridge=(arc.astype(np.float32)/255.)*.84*smooth((x-545.)/23.)
    light=np.maximum(light,bridge)
    p.put('arc',137,white(light),keys(1237,1288,0,-32,ARC))
def small_print(p,f):
    for n in [1237,1238,1239,1240,1241,1242,1243]:
        sample=f[1278 if n==1243 else n][131:205,1663:1920,1].astype(np.float32)
        a=unit((sample-12.)/243.)*smooth((sample-25.)/22.)
        p.hold('corner_second_'+str(n),180,white(a),n,n if n<1243 else 1325,1663,131)
def crowd(p,f):
    # Three moving pools of blue-black silhouettes remain below the white type.
    block=[1237,1242,1247,1252,1257,1262,1267,1272,1277,1282,1287]
    for i,n in enumerate(block):
        offset=ARC[n-1237]
        x0,y0=76,329+offset
        cut=f[n][y0:y0+442,x0:x0+558].astype(np.float32)
        h,w=cut.shape[:2]
        L=cut[:,:,1]
        y,x=np.indices((h,w),dtype=np.float32)
        dark=unit((13.-L)/11.3)*smooth((12.5-L)/8.)
        dark*=smooth((blur(L,18.)-L+2.65)/5.1)
        dark=np.maximum(dark,unit((8.5-L)/4.9))
        guard=poly((h,w),[(1,296),(20,175),(83,156),(131,207),(204,201),
            (270,170),(301,99),(287,42),(346,1),(415,65),(447,147),
            (510,194),(554,333),(511,388),(273,427),(78,396)])
        a=dark*blur(guard,7.2)
        wash=encode([4.,2.,1.],blur(a,.68)*.94)
        last=block[i+1]-1 if i+1<len(block) else 1288
        motion=keys(n,last,x0,329,ARC[n-1237:])
        p.put('echo_procession_'+str(n),114,wash,motion)
def register(f,refs,region,fn):
    imgs=[]
    x,y,w,h=region
    for n in refs:
        dx,dy=fn(n)
        im=f[n][y+dy:y+dy+h,x+dx:x+dx+w,1]
        assert im.shape==(h,w),(n,im.shape,w,h)
        imgs.append(im)
    return np.asarray(imgs,dtype=np.float32)
def dryword(v,seed):
    # A sharp serif core and restrained particulate pressure outside the outline.
    mid=np.mean(v,axis=0)
    core=unit((mid-37.)/212.)*smooth((mid-59.)/69.)
    grain=field(seed,core.shape)
    side=np.maximum(blur(core,3.2)*.56,blur(core,7.4)*.43)
    side*=unit(.75+.95*grain)
    side=unit(side*1.53+blur(core,5.)*.27)
    return np.maximum(core,side)
def chant(p,f):
    refs=[1271,1275,1278,1284,1288]
    nothing=register(f,refs,(95,385,363,100),lambda n:(0,VOID[n-1240]))
    light=dryword(nothing,774)
    # Clear the intersecting edge of the spark at the ascender.
    light[:11]=0
    void_path=keys(1240,1288,95,385,VOID)
    yv,xv=np.indices(light.shape,dtype=np.float32)
    cutting=smooth((yv-4.)/12.)*smooth((96.-yv)/14.)*smooth((xv-9.)/16.)*smooth((359.-xv)/16.)
    p.put('shadow_nothing',141,encode([16.,14.,14.],cutting*.90),void_path)
    p.put('word_nothing',143,white(light),void_path)
    grows=register(f,refs,(454,385,313,100),lambda n:(0,VOID[n-1240]))
    avg=grows.mean(0)
    core=dryword(grows,816)
    y,x=np.indices(core.shape,dtype=np.float32)
    shaft=smooth((35.-np.abs(x+454.-476.-.53*(y+385.)))/10.)
    core*=1.-shaft*(1.-smooth((avg-146.)/74.))
    core[:10]=0
    core[86:]=0
    shape=unit(core*1.1)
    shifts=[0. if n>=1267 else SLIDE[n-1248] for n in range(1248,1289)]
    moves=keys(1248,1288,454,385,VOID[8:],shifts)
    bank=blur(c.dilate(shape,np.ones((11,12),np.uint8)),4.2)
    shadow=encode([10.,9.,11.],unit(bank*1.07))
    p.put('shadow_grows',140,shadow,[[n,x,y,s,float(np.interp(n,[1248,1257,1266,1271,1288],[.86,.84,.78,.74,.62])),r] for n,x,y,s,a,r in moves])
    p.put('word_grows_guide',144,white(shape),
       [[n,x,y,s,float(np.interp(n,[1248,1251,1254,1260,1264,1268],[0.,.06,.21,.41,.74,.95])),r] for n,x,y,s,a,r in moves])
    for a,b,sigma,peak in [(1248,1250,5.1,.73),(1251,1254,4.35,.72),(1255,1259,3.45,.61),(1260,1264,2.3,.39),(1265,1268,1.5,.22)]:
        mote=field(a,core.shape)
        alpha=unit(blur(core,sigma)*(.92+.38*mote))
        path=[[n,x,y,s,peak,r] for n,x,y,s,_,r in moves if a<=n<=b]
        p.put('word_grows_rack_'+str(a),145,white(alpha),path)
    h=register(f,[1267,1271,1275,1278,1284,1288],(837,374,229,105),lambda n:(0,HERE[n-1265]))
    avg=h.mean(0)
    a=unit((avg-61.)/191.)*smooth((avg-86.)/71.)
    a=np.maximum(a,blur(a,4.5)*.38*unit(.76+.66*field(967,a.shape)))
    path=keys(1265,1288,837,374,HERE)
    yv,xv=np.indices(a.shape,dtype=np.float32)
    pad=smooth((yv-6.)/9.)*smooth((95.-yv)/9.)*smooth((xv-8.)/8.)*smooth((216.-xv)/14.)
    p.put('shadow_here',140,encode([45.,44.,49.],unit(pad*(.71+.13*field(893,a.shape)))),path)
    p.put('word_here',146,white(unit(a*1.115)),path)

def final_strike(p,f):
    # Holdout masks were painted against the restrained plate before
    # the grey impression and specular pass. The final animated
    # registration lives independently of this material guide.
    p.layers=[part for part in p.layers if not part['name'].startswith(('word_grows','shadow_grows'))]
    for part in p.layers:
        if part['name']=='blackletter_NO':
            part['keys']=[[n,u,v+round(float(np.interp(n,[1289,1307,1311,1316],[4.,3.6,1.,0.]))),s,a,r]
                        for n,u,v,s,a,r in part['keys']]
        if part['name']=='blackletter_TO':
            part['keys']=[[n,u,v+3,s,a,r] for n,u,v,s,a,r in part['keys']]
    refs=[1271,1275,1278,1284,1288]
    grows=register(f,refs,(454,385,313,100),lambda n:(0,VOID[n-1240]))
    avg=grows.mean(0)
    y,x=np.indices(avg.shape,dtype=np.float32)
    shaft=smooth((35.-np.abs(x+454.-476.-.53*(y+385.)))/10.)
    # A narrow serif disappears behind the diagonal metal highlight in
    # isolated exposures. Trace it between the two visible endpoints.
    core=unit((avg-43.)/205.)*smooth((avg-48.)/37.)
    core*=1.-shaft*(1.-smooth((avg-151.)/60.))
    core[:12]=0
    core[87:]=0
    line=np.zeros_like(core,dtype='uint8')
    c.line(line,(254,20),(238,79),226,1,c.LINE_AA)
    c.line(line,(246,18),(259,18),194,1,c.LINE_AA)
    core=np.maximum(core,line.astype(np.float32)/255.)
    # A cool grey relief is struck at once. The thin bright ink comes
    # up to white over a second, while the dry edge remains independent.
    dist=c.distanceTransform((core<.47).astype(np.uint8),c.DIST_L2,5)
    shifts=[0. if n>=1267 else SLIDE[n-1248] for n in range(1248,1289)]
    register_y=[22,23,22,21,20,20,19,18,17,16,16,15,14,13,12,11,11,10,9,8,7,7,7]+VOID[31:]
    moves=keys(1248,1288,454,385,register_y,shifts)
    bright=[(1248,.01),(1250,.093),(1253,.197),(1257,.355),(1260,.482),
            (1264,.63),(1268,.75),(1274,.937),(1278,1.)]
    alpha=lambda n:float(np.interp(n,[r[0] for r in bright],[r[1] for r in bright]))
    p.put('word_grows_core',144,white(core,255),[[n,u,v,s,alpha(n),r] for n,u,v,s,_,r in moves])
    # Local tooth around the outline scatters uniformly into clean paper.
    # Multiple strikes keep the same silhouette without freezing the grain.
    for a,b in [(1248,1251),(1252,1257),(1258,1261),(1262,1265),(1266,1270),
                (1271,1275),(1276,1281),(1282,1288)]:
        rnd=np.random.default_rng(a*313)
        pressure=np.interp(dist,[0,1,3,5,7,9,11,13,16],[1.,.96,.83,.69,.55,.38,.23,.095,.0])
        grains=rnd.random(dist.shape,dtype='float32')
        coat=unit((pressure-grains+.08)/.14)
        coat=unit(coat*.88+pressure*.17)
        path=[[n,u,v,s,1.,r] for n,u,v,s,_,r in moves if a<=n<=b]
        p.put('shadow_grows_'+str(a),142,encode(ECHO_RGB,coat),path)
    for n,u,v,s,_,r in moves:
        if n in HOLDS:continue
        mast,slope,hinge=hermite(PINS,n)[:3]
        d=x+u-mast-(y+v)*slope*.001
        pit=field(548+n,x.shape)+.42*field(991+n,x.shape,2)
        silver=smooth((13.-np.abs(d))/6.)*smooth((10.-dist)/7.)
        silver*=smooth((pit-1.11)/.46)
        p.unique('shadow_spark',143,n,white(silver*.53,227),u,v)

def pale_type(f,region):
    # Blue-black display type on transparent ground. Median opacity suppresses
    # the foreground crest as well as any silver shaft crossing a letter.
    x,y,w,h=region
    estimates=[]
    for n in (1307,1310,1313,1315,1317,1318):
        im=f[n][y:y+h,x:x+w].astype(np.float32)
        b,g,r=c.split(im)
        gray=smooth((b-r+17.)/22.)*smooth((104.-b)/27.)*smooth((85.-g)/20.)
        if x==0:
            gray=smooth((93.-b)/17.)*smooth((89.-g)/17.)*smooth((83.-r)/22.)
        density=unit((g-2.)/56.)*gray
        estimates.append(density)
    weight=np.median(estimates,axis=0)
    fine=np.max(estimates,axis=0)
    # Aged digital edges retain a grainy perimeter around the blackletter.
    dense=smooth((blur(weight,2.)-.14)/.49)
    a=np.maximum(weight,np.minimum(fine,dense*.82))
    if x==0:
        grain=field(151+y,a.shape)
        a=unit(.7*estimates[-1]+.3*a+grain*.11*unit(blur(a,3.)*4.))
    yv,xv=np.indices(a.shape,np.float32)
    xv+=x
    yv+=y
    rod=smooth((20.-abs(xv-454.-.52*yv))/6.)
    if y>300:
        # Restrict the shaft knockout to the area before the top bar of F.
        a*=1.-rod*(1.-smooth((xv-829.)/12.))
        a*=smooth((yv-562.)/33.)
        # The diagonal furthest from the hinge is a plane of snow.
        a*=1.-smooth((xv+1.39*yv-2614.)/115.)*smooth((xv-1558.)/49.)
    return encode(ECHO_RGB,a)
def large(p,f):
    for name,region in [('NO',(0,0,400,250)),('LIFE',(809,0,505,254)),('TO',(0,567,1665,249))]:
        img=pale_type(f,region)
        x,y=region[:2]
        if name=='LIFE':
            # The broad painted crest is visible between vertical stems.
            # Pull thin counters back out of the authority field.
            u=np.arange(x,x+img.shape[1])[None,:]
            v=np.arange(y,y+img.shape[0])[:,None]

            plate=img[:,:,3].astype(np.float32)/255.
            column=plate[:120].mean(0)
            kept=smooth((column-.025)/.23)
            retained=np.maximum(kept[None,:],smooth((v-134.)/66.))
            plate*=.54+.46*retained
            plate+=field(888,plate.shape)*.125*unit(blur(plate,3.)*4.)
            # Preserve hand-cut crossbars that overlap the moving white
            # emblem. Coordinates are local to the large type exposure.
            fine=np.zeros_like(plate,dtype=np.uint8)
            for points,width in [
                ([(35,215),(119,215),(126,207),(128,185),(128,142)],4),
                ([(151,8),(198,8)],3),([(151,214),(196,214)],4),
                ([(217,7),(251,7)],3),([(214,211),(266,211)],3),
                ([(245,72),(273,72),(282,76),(287,91),(291,117)],4),
                ([(289,5),(291,121)],4),([(314,0),(317,91)],4),
                ([(345,213),(440,213),(441,153)],4),
                ([(367,70),(397,70),(405,81),(408,112)],4),
                ([(405,6),(410,121)],5),([(438,0),(441,94)],4)]:
                c.polylines(fine,[np.int32(points)],False,205,width,c.LINE_AA)
            edge=blur(fine.astype(np.float32)/255.,2.8)
            edge=unit(edge*(.91+.64*field(727,edge.shape)))
            img=encode(ECHO_RGB,np.maximum(plate,edge))
        keys1=keys(1289,1319,x,y,ECHO)
        if name=='TO':
            keys1=keys(1289,1319,x,y,[*ECHO[:16],1,1,0,0,0,-1,-1,-2,-2,-2,-2,-3,-3,-4,-4])
        # Extend each oversized word past the nominal edge. The crop in
        # the camera reveals a little more of the stem during the first drop.
        if y==0:
            extra=c.copyMakeBorder(img[:1],80,0,0,0,c.BORDER_REPLICATE)[:80].copy()
            img=np.vstack([extra,img])
            keys1=[[n,u,v-80,s,a,r] for n,u,v,s,a,r in keys1]
        if name!='NO':
            a=img[:,:,3].astype(np.float32)/255.
            grain=field(947+x,a.shape)
            fringe=blur(a,2.6)
            fracture=unit(blur(a,.52)+.285*grain*smooth(fringe*4.3)*(1.-smooth((fringe-.58)/.46)))
            img=encode(ECHO_RGB,fracture)
        p.put('blackletter_'+name,113,img,keys1)
        a=img[:,:,3].astype(np.float32)/255.
        fat=c.dilate(a,np.ones((4,26),np.uint8))
        grain=field(3456+x+y,a.shape)
        smear=unit(blur(fat,4.6)*1.12+.45*grain*smooth(blur(fat,6.4)*3.))
        ghost=encode(ECHO_RGB,smear)
        p.hold('blackletter_erode_'+name,113,ghost,1320,1322,x,y-80 if y==0 else y)
        p.hold('blackletter_jump_'+name,113,ghost,1323,1325,x-112,y-80 if y==0 else y)
def verse(p,f):
    flag=lambda n:(0,VERSE[n-1289])
    inputs=[1290,1293,1297,1301,1307,1310,1313,1315,1318]
    for name,x,y,w,h in [('NO',199,350,156,113),('LIFE',449,350,182,113),('TO_BE_FOUND',447,466,546,113)]:
        times=register(f,inputs,(x,y,w,h),flag)
        dark=np.percentile(times,15,axis=0)
        med=np.mean(times,axis=0)
        a=unit((med*.19+dark*.81-5.)/248.)*smooth((dark-9.)/39.)
        # A small reserved matte protects the engraved central shaft.
        vv,uu=np.indices(a.shape,dtype=np.float32)
        guard=smooth((71.-abs(uu+x-461.-(vv+y)*.525))/40.)
        a*=1.-guard*(1.-smooth((dark-79.)/79.))
        a[:17]=0
        a[94:]=0
        print_path=keys(1289,1319,x,y,VERSE)
        if name=='TO_BE_FOUND':
            back=blur(c.dilate(a,np.ones((9,9),np.uint8)),1.35)
            p.put('shadow_found',148,encode([11,8,16],back*.86),print_path)
        p.put('line_'+name,149,white(unit(a*1.145),255),print_path)
    # At F1320 the serif lettering bleeds in the horizontal direction and
    # jumps left three frames later. Capture the displaced dots as ink.
    for i,n in enumerate((1320,1321,1322,1323,1324,1325)):
        dx=-112 if n>=1323 else 0
        dy=VERSE[n-1289]
        for name,x,y,w in [('NO',190,355,176),('LIFE',441,355,197),('TO_BE_FOUND',431,471,583)]:
            top=y+dy
            left=x+dx
            l=f[n][top:top+102,left:left+w,1].astype(np.float32)
            thick=unit((l-8.)/245.)*smooth((l-50.)/134.)
            vv,uu=np.indices(l.shape,np.float32)
            rod=smooth((17.-abs(uu+left-454.-(vv+top)*.52))/7.)
            thick*=1.-rod*(1.-smooth((l-147.)/75.))
            thick[:12]=0
            thick[92:]=0
            p.unique('burst_'+name,151,n,white(thick,255),left,top)
def export():
    p=Board()
    ids=[1237,1238,1239,1240,1241,1242,1247,1252,1257,1262,1267,
         1271,1272,1275,1277,1278,1282,1284,1287,1288,1290,1293,1297,
         1301,1307,1310,1313,1315,1317,1318,1320,1321,1322,1323,1324,1325]
    f=frames(ids)
    carry(p)
    stars(p,f)
    small_print(p,f)
    crowd(p,f)
    chant(p,f)
    large(p,f)
    verse(p,f)
    p.marked('type_matte')
    final_strike(p,f)
    p.marked('type')
    print(len(p.layers),'word and gesture plates',flush=True)
if __name__=='__main__':export()
