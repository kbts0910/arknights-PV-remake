"""Oblique cemetery plane, snow, travelling red wash and the weathered mast."""
from board import *
from pigment import pigment
def pin(n):
    return hermite(PINS,n)
def interpolate(n,k):
    return float(np.interp(n,[t[0] for t in k],[t[1] for t in k]))
def pan(n,last,z,src,name,p,dist,opacity=1.):
    dx,dy=dist
    keys=[]
    for t in range(n,last+1):
        step=(surface_at(t)-n)/(last-n)
        x=int(round(-max(0,dx)+dx*step))
        y=int(round(-max(0,dy)+dy*step))
        a=interpolate(t,opacity) if isinstance(opacity,list) else opacity
        keys.append([t,x,y,1.,a,0.])
    p.put(name,z,src,keys,trim=False)
def dusk(seed=1781):
    sh=(908,2128)
    y,x=np.indices(sh,dtype=np.float32)
    level=26.-13.*smooth((x-320.)/1230.)-9.3*smooth((y-184.+.18*x)/750.)
    level+=field(seed,sh,246)*1.83+field(seed*3,sh,82)*.79+field(seed*9,sh,1)*.43
    level+=3.2*np.exp(-np.square((y+.57*x-853.)/112.))
    return u8(np.dstack((level+4.8,level,level-1.1)))
def haze():
    sh=(1032,2320)
    y,x=np.indices(sh,dtype=np.float32)
    # Slightly oblique translucent surfaces in the distance.
    q=y+.7*x
    shade=field(326,sh,132)
    band=unit(.23*np.exp(-np.square((q-1221.)/122.))+.17*np.exp(-np.square((q-1427.)/59.)))
    band*=smooth((x-109.)/263.)*smooth((1744.-x)/234.)
    stripes=np.maximum(0.,np.cos(q/107.+.113*shade))**9
    a=band*(1.+.23*shade)+stripes*.052
    return encode([54,46,43],a)
def iron(distant):
    sh=(695,675) if distant else (540,532)
    h,w=sh
    A=np.zeros((h,w,4),np.uint8)
    rng=np.random.default_rng(723 if distant else 827)
    charcoal=(4,3,4,216)
    if distant:
        c.line(A,(52,4),(655,625),charcoal,13,c.LINE_AA)
        c.line(A,(87,-10),(640,567),(19,17,16,155),14,c.LINE_AA)
        for i in range(5):
            x=132+116*i
            y=80+121*i
            c.line(A,(x-57,y+41),(x+86,y-69),(38,35,32,100),4,c.LINE_AA)
            c.ellipse(A,(x,y),(18,27),-48.,0,360,charcoal,-1,c.LINE_AA)
            c.circle(A,(x-2,y-9),6,(146,141,134,182),-1,c.LINE_AA)
            c.circle(A,(x+4,y+28),7,(106,100,98,194),-1,c.LINE_AA)
        c.line(A,(443,98),(574,235),(137,132,129,86),6,c.LINE_AA)
    else:
        c.line(A,(148,56),(381,504),(3,4,13,222),25,c.LINE_AA)
        c.line(A,(69,397),(415,140),(4,4,7,245),30,c.LINE_AA)
        c.line(A,(302,235),(470,421),(8,8,11,145),21,c.LINE_AA)
        c.line(A,(244,38),(287,355),(9,8,15,153),11,c.LINE_AA)
        c.circle(A,(243,261),31,(6,5,17,231),-1,c.LINE_AA)
        for _ in range(56):
            t=rng.uniform(.1,.94)
            x=69+343*t
            y=397-256*t
            pt=(round(x+rng.normal()*8),round(y+rng.normal()*14))
            c.circle(A,pt,int(rng.integers(2,11)),(37,30,28,183),-1,c.LINE_AA)
    return shade_fade(A,5.7 if distant else 9.1)
def snowfield(seed,number,blur_amount):
    # Frequencies and velocities are independent for each depth slice.
    rng=np.random.default_rng(seed)
    shape=(1100,2260)
    A=np.zeros(shape,np.float32)
    for j in range(number):
        x,y=int(rng.uniform(0,shape[1])),int(rng.uniform(0,shape[0]))
        width=rng.choice([1.,1.7,2.3,3.5,5.5],p=[.56,.28,.1,.05,.01])
        if blur_amount>2.4:width*=1.44
        strength=rng.uniform(.025,.33) if j%10 else rng.uniform(.13,.47)
        if width>3:strength*=.43
        c.line(A,(x,y),(x+round(width*.63),y+round(width*1.62)),float(strength),max(1,round(width*1.5)),c.LINE_AA)
    return encode([160,153,151],blur(A,blur_amount))
def snowplate(p):
    p.hold('red_field',1,np.full((816,1920,3),RED,np.uint8),START,END,trim=False)
    pan(1222,1305,2,dusk(),'night_plane',p,(166,-78))
    pan(1222,1305,3,haze(),'ridge',p,(348,-202),[(1222,1.),(1236,.92),(1250,.47),(1272,.32),(1297,.18)])
    p.put('stakes_far',4,iron(True),[[1222,1247,-29,1.,.12,0],[1228,1328,-66,1.,.73,0],[1233,1395,-97,1.,.88,0],[1267,1856,-308,1.,.64,0]])
    p.put('cross_near',5,iron(False),[[1222,286,598,1.,.6,0],[1257,607,471,1.,.81,0],[1286,845,326,1.,1.,0],[1304,1014,244,1.,.91,0]])
    pan(1222,1305,6,snowfield(510,1171,1.9),'flurry_far',p,(269,173),[(1222,.43),(1236,.59),(1251,.44),(1278,.37),(1298,.22),(1305,.07)])
    pan(1222,1305,7,snowfield(537,284,4.5),'flurry_near',p,(-332,242),[(1222,.39),(1236,.47),(1250,.31),(1298,.14),(1305,.03)])
    pan(1222,1305,8,snowfield(717,1350,1.23),'drift',p,(142,-45),[(1222,.08),(1245,.19),(1280,.123),(1298,.087),(1305,.04)])
    # Layers of low-contrast light follow the slanted planes behind the
    # graves. They fade as the camera pulls down toward the torn flag.
    y,x=np.indices((816,1920),dtype=np.float32)
    v=smooth((x-145.)/387.)*smooth((y-190.)/323.)*smooth((1806.-x)/653.)*9.1
    v+=np.exp(-np.square((x-619.)/287.)-np.square((y-682.)/178.))*11.3
    v+=smooth((x-934.)/393.)*smooth((y-54.)/162.)*8.9
    v+=np.exp(-np.square((x-132.)/331.)-np.square((y-279.)/251.))*6.3
    v*=np.clip(1.+field(663,v.shape,134)*.12+field(319,v.shape,56)*.057,.58,1.36)
    cloud=encode([64,57,56],v/42.)
    p.put('sloping_light',3.4,cloud,[[n,0,0,1.,a,0.] for n,a in [(1222,.86),(1236,.58),(1248,.43),(1257,.37),(1269,.27),(1288,.11),(1304,.02)]])
    duskcoat=encode([1.,1.,2.],.48+.46*smooth((x-120.)/721.)-.27*smooth((y-463.)/292.))
    shade=smooth((y-356.)/302.)*smooth((777.-x)/453.)
    p.put('vignette',3.8,encode([1.,1.,2.],shade*.48),[[n,0,0,1.,a,0.] for n,a in [(1236,0.),(1242,.61),(1253,.8),(1268,.85),(1288,.75),(1299,.87)]])
    p.put('dusk_grow',3.7,duskcoat,[[n,0,0,1.,a,0.] for n,a in [(1236,.0),(1253,.08),(1266,.19),(1278,.29),(1294,.44),(1305,.47)]])
    # A stronger diagonal flake remains well behind the cloth.
    m=np.zeros((239,184,4),np.uint8)
    c.line(m,(40,43),(142,179),(148,141,136,194),13,c.LINE_AA)
    c.circle(m,(117,135),22,(155,152,146,186),-1,c.LINE_AA)
    c.circle(m,(71,82),10,(144,143,141,134),-1,c.LINE_AA)
    c.ellipse(m,(122,148),(15,45),-34.,0,360,(165,159,153,187),-1,c.LINE_AA)
    p.put('near_particle',8,shade_fade(m,7.4),[[1222,1458,488,1.,.025,0],[1232,1539,429,1.,.56,0],[1251,1727,272,1.,.81,0],[1265,1891,109,1.,.42,0],[1268,1911,94,1.,0.,0.]])
    # Luminance-controlled transition. A stationary granular contour means
    # the wash grows from dark values, rather than sliding a hard boundary.
    sh=(272,640)
    y,x=np.indices(sh,np.float32)
    x*=3.
    y*=3.
    timing=np.float32([
      [1303.7,1304.,1303.9,1302.6,1301.3,1300.6,1299.8,1298.8,1298.],
      [1304.,1303.7,1303.1,1301.9,1301.,1300.2,1299.1,1298.6,1297.7],
      [1303.1,1302.4,1301.6,1301.3,1300.7,1299.7,1298.9,1298.2,1297.6],
      [1301.,1300.2,1299.7,1300.6,1300.4,1299.3,1298.6,1298.,1297.4],
      [1299.,1298.8,1299.4,1300.1,1299.9,1299.1,1298.8,1297.9,1297.],
      [1298.6,1298.4,1299.1,1299.8,1299.7,1299.2,1298.9,1297.8,1297.]])
    pigment(p,timing,sh)
def falloff(p):
    sh=(554,772)
    y,x=np.indices(sh,np.float32)
    edge=y-.739*(732.-x)
    crease=edge-69.
    grit=field(717,sh,61)*2.7+field(431,sh,9)*.86+field(786,sh,1)*1.02
    dots=(np.cos((x-287.)*.101)>0.55)*np.exp(-np.square(crease/12.))
    paper=55.+.012*x+grit-14.*np.exp(-np.square(crease/14.))-4.8*dots
    color=np.dstack((paper+12.,paper+2.6,paper))
    # The grey plane thins out as the camera rolls toward the flag.
    soft=encode(color,smooth((edge+38.)/44.))
    p.put('snowplane',10,soft,[[1222,1436,493,1.,.97,0],[1270,1300,380,1.,.96,0],[1299,1210,369,1.,.96,0],[1307,1194,353,1.,.95,0]],trim=False)
    # Subsequent exposures resolve the near rail and the irregular edge.
    # A thin dark seam eats through the snow before the larger flakes.
    chunks=field(761,sh,54)*.32+field(743,sh,11)*.078+field(819,sh,2)*.045
    rag=field(921,sh,9)*1.65+field(873,sh,1)*.9
    heat=field(831,sh,57)*.19+field(611,sh,39)*.11
    for n in range(1308,1322):
        if n in HOLDS:continue
        step=n-1308
        left=1192-round((n-1308)*1.91)
        top=352-round((n-1308)*.75)
        irregular=smooth((edge+rag+9.-.68*step)/3.)
        scratch=(np.sin((x*.105+2.))+.75*field(561,sh,11))*.52
        warmth=np.absolute(crease+rag*.6)
        erode=smooth((10.4-(warmth-rag*.28))/6.)
        rate=interpolate(n,[(1308,2.1),(1311,1.48),(1314,.43),(1315,-.21),(1316,-.65),(1318,-.81)])
        seam=1.-erode*smooth((scratch+heat+1.1-rate-warmth*.104)/.44)
        if n>=1315:
            rate=interpolate(n,[(1315,1.45),(1316,1.03),(1317,.81),(1318,.16),(1320,-1.35),(1321,-1.7)])
            sector=rate-.00291*edge+.0021*(x-545.)+chunks
            sector+=.21*np.exp(-np.square((crease+19.)/11.))
            seam*=smooth((sector+rag*.025)/.23)
        shade=encode(color,irregular*seam)
        p.unique('bank_chips',10,n,shade,left,top)
    # Remnant metal flashing behind the flag point.
    y1,x1=np.indices((154,206),np.float32)
    ridge=y1+.816*x1
    grain=field(553,x1.shape,4)*12.+field(526,x1.shape)*9.
    tint=83.+10.*np.cos(.77*ridge)+grain
    railtex=np.dstack((tint+29.,tint+8.,tint))
    for n in range(1299,1326):
        if n in HOLDS:continue
        point=interpolate(n,[(1299,299),(1308,254),(1314,224),(1318,192),(1325,173)])
        u=ridge-point
        density=interpolate(n,[(1299,-175),(1314,-55),(1318,-28),(1320,3),(1321,15),(1322,30),(1324,57),(1325,93)])
        shine=unit(smooth(u+grain*.13)*.82+np.exp(-np.square((u+5.)/1.7))*.71)
        shine*=smooth((grain+np.sin(ridge*.871)*16.+3.-density)/12.)
        p.unique('bright_edge',12,n,encode(railtex,shine),1714,662)
    rail=np.zeros((462,822,4),np.uint8)
    c.line(rail,(54,442),(798,8),(7,4,5,246),12,c.LINE_AA)
    p.put('lower_seam',11,shade_fade(rail,1.8),[[1287,1299,728,1.,.84,0],[1299,1243,642,1.,.97,0],[1305,1232,603,1.,.91,0]])
    rail[:,:,:3]=RED
    p.put('lower_seam_red',11,shade_fade(rail,.85),[[1306,1232,597,1.,.96,0],[1312,1214,581,1.,1.,0],[1317,1200,574,1.,.95,0]])

def pole(p):
    # Rebuild the specular profile from two measured cross-sections. Coordinates
    # in shaft space keep pits attached to metal during camera motion.
    near=np.float32([21,21,24,31,40,47,53,60,66,72,77,81,87,98,110,122,134,146,152,154,147,136,124,113,105,100,94,92,87,60,32,19,13,13,16,16,17,17,17])
    middle=np.float32([17,17,19,29,40,49,58,65,72,77,81,86,91,100,109,117,131,149,165,175,170,155,139,123,112,104,97,91,86,83,66,32,17,15,15,15,15,15,15])
    far=np.float32([0,0,2,11,27,41,57,67,74,78,83,88,94,101,111,126,145,164,178,184,181,161,140,125,112,101,94,88,82,80,70,30,8,8,14,16,17,16,16])
    grain=field(931,(1200,80))
    pits=field(782,(1200,80),3)
    rough=field(293,(1200,80),2,3)
    Y,X=np.indices((816,594),dtype=np.float32)
    for n in range(1222,1326):
        if n in HOLDS:continue
        x0,sl,knot=pin(n)[:3]
        left=round(float(x0))-62
        d=X+left-x0-Y*sl*.001
        t=smooth((n-1234.)/67.)
        middle_weight=interpolate(n,[(1222,0.),(1231,.0),(1248,.36),(1268,1.)])
        far_weight=interpolate(n,[(1268,0.),(1295,.69),(1314,1.)])
        vr=np.float32((Y-knot)*(1.044-t*.096)+756.)
        ur=np.float32(d+40.)
        def moved(img):return c.remap(img,ur,vr,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
        metal=(moved(grain)*37.+moved(pits)*17.+moved(rough)*20.)*(1.241-t*.34)
        profile=(1.-far_weight)*((1.-middle_weight)*near+middle_weight*middle)+far_weight*far
        steel=np.interp(d,np.arange(-19,20),profile).astype(np.float32)
        facets=steel+metal*smooth((steel-11.)/132.)
        facets+=np.sin((Y-knot)*.029)*4.9+np.cos((Y-knot)*.016)*4.
        facets-=smooth((Y-469.)/309.)*15.
        edges=smooth((d+16.9)/1.35)*smooth((13.55+t-d)/1.35)
        color=np.dstack((facets+13.,facets,facets-4.))
        if n>=1312:
            cut=interpolate(n,[(1312,0),(1317,10),(1318,31),(1320,58),(1321,71),(1322,90),(1323,111),(1325,131)])
            threshold=cut+np.maximum(0,Y-404.)*max(0,n-1316)*.025
            density=smooth((facets-threshold+11.+moved(grain)*13.)/22.)
            edges*=density
        shaft=encode(color,edges)
        sigma=PULL.get(n,0.)
        if n<1227:
            # A nearly circular bokeh disk sweeps the steel at the cut.
            span=round(interpolate(n,[(1222,41),(1223,32),(1224,22),(1225,14),(1226,8)]))
            spread=c.blur(premul(shaft),(span|1,1))
            q=shade_fade(straight(spread),sigma*.54)
            glow=float(np.interp(n,[1222,1224,1226],[1.35,1.14,1.03]))
            q[:,:,:3]=u8(q[:,:,:3].astype(np.float32)*glow)
            q[:,:,3]=u8(q[:,:,3].astype(np.float32)*min(glow,1.12))
        else:
            q=shade_fade(shaft,sigma)
        p.unique('shaft',30,n,q,left)
        if n>=1307:continue
        # Frayed knot around the staff, with a pair of stretched cords.
        lock=np.zeros((124,171,4),np.uint8)
        c.line(lock,(47,50),(113,24),(15,12,19,245),8,c.LINE_AA)
        c.line(lock,(45,56),(122,29),(7,5,15,248),4,c.LINE_AA)
        c.line(lock,(45,56),(96,42),(39,21,32,208),2,c.LINE_AA)
        for j in range(3):
            c.ellipse(lock,(43,56+j*2),(21,5),-28,170,356,(6,4,9,255),4,c.LINE_AA)
            c.ellipse(lock,(43,56+j*2),(21,5),-28,176,337,(37,28,40,230),2,c.LINE_AA)
        c.ellipse(lock,(43,56),(19,6),-28,220,279,(128,122,144,242),1,c.LINE_AA)
        tx=int(round(x0+knot*sl*.001))-43
        ty=int(round(knot))-56
        p.unique('binding',54,n,shade_fade(lock,max(.46,sigma)),tx,ty,float(np.interp(n,[1222,1298,1306],[1.,1.,.11])))
def export():
    p=Board()
    snowplate(p)
    falloff(p)
    pole(p)
    p.marked('atmosphere')
    print(len(p.layers),'environment plates',flush=True)
if __name__=='__main__':export()
