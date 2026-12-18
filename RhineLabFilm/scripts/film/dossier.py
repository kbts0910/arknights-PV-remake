"""Fine diffusion on the near fan. The focal plane remains on the case titles."""
from lens import *

@lru_cache(maxsize=2)
def fan_masks(intro):
    x=X[:,:845];y=Y
    k=1 if intro else 0
    diagonal=smooth((y-(421+54*k+x*(.317+.053*k)+.00045*x*x))/56.)
    lower=smooth((797-10*k-x)/96.)*smooth((y-689)/74)
    xdepth=.12+.88*smooth((330-x)/203)
    matte=np.maximum(diagonal,lower)
    # Keep titles, the dark status lamps and the sharp contact prints
    # outside the depth-of-field pass. The founder's rack is nearer.
    h=smooth((x-206)/55)*smooth(((728 if intro else 706)-y)/28)
    matte*=1-h
    # A blur on the lit edge must not bleed into small operator text.
    for l,t,w,b in [(0,690,185,64),(0,792,268,36),(0,922,396,84)]:
        matte*=1-mask(l-22,t-15,w+38,b+31,20)[:,:845]
    return (matte*xdepth,matte)

def fan(a,f):
    left=a[:,:845]
    depth,mask2=fan_masks(f<2360)
    weight=cv.LUT(left[:,:,1],clip((U-136)/66.))
    d=depth*weight
    soft=blur(left,1.09 if f<2360 else 4.14)
    original=blend(left,soft,d*.968)
    k=np.interp(U,[0,113,158,178,205,218,238,249,255],[0,0,.03,.54,1,.71,.23,0,0]).astype('float32')
    shift=np.array([3.24,1.42,.71] if f<2360 else [1.6,.3,-.16],'float32')
    color=cv.LUT(original,to8((U[:,None]+k[:,None]*shift))[None])
    left[:]=blend(original,color,mask2*weight)

def rulings(a,k,alpha):
    # On the acetate a line of ruling has a different apparent pitch on
    # the left and right. Inverse perspective keeps the pattern anchored
    # to the moving glass. Do not apply it to dark labels or white foil.
    panel=a[546:,787:]
    wx=(X[:,787:]-960)/k
    wy=(Y[546:]-540)/k
    x=wx-164
    d=1+.000322*x
    phase=(.0852*x-.1571*wy)/d
    edge=378+(wx+155)*.1146
    under=edge-wy
    cov=smooth((under-24)/65)*smooth((wx-5)/94)*smooth((942-wx)/51)
    grey=cv.LUT(panel[:,:,1],clip((U-173)/35)*clip((237-U)/16))
    amount=(smooth((wy-36)/181)*3.51*cov)*grey
    lines=np.sin(phase*6.283185307)
    # Warm penumbra on the bottom bevel and soft contact shadow.
    crossing=smooth((wx+174)/33)*smooth((965-wx)/25)
    bevel=(1-smooth((abs(under-4)-2)/18))*crossing
    cast=smooth((25-under)/24)*smooth((under+42)/36)*crossing
    weave=amount*(lines+.097*np.sin(phase*12.56637+.787))
    shade=cv.LUT(panel[:,:,1],clip((U-130)/81))
    rail=smooth((40-under)/10)*smooth((under-6)/18)*crossing
    spill=(1-smooth((under+19)/16))*crossing
    seam=(1-smooth((abs(under+7)-3)/9))*crossing
    q=(3.45*bevel+7.52*cast+9.1*rail+6.24*seam+5.15*spill)*shade*alpha
    colour=np.dstack([weave*alpha-q*1.497,weave*alpha-q*1.027,weave*alpha-q*.682])
    panel[:]=cv.add(panel,colour,dtype=cv.CV_8U)

def bench(a,f):
    # Follow the projective footprint of the optical plate. The contact
    # shadow falls below its bottom edge and to the right of the bevel.
    for first,study,title,plate,last in [(2423,2464,2725,3014,3025),(3074,3085,3372,3622,3635),
                                          (3673,3673,3816,4173,4186),(4215,4222,4373,4686,4699),
                                          (4741,4774,5280,5250,5251)]:
        if first<=f<=last:break
    else:return
    scale=curve(f,(first,.96),(study+35,.962),(title,.985),(plate,1.001))
    level=curve(f,(first,0),(first+14,1),(plate,1),(plate+4,0))
    if level<.005:return
    x0=960-155*scale;x1=960+948*scale
    y0=540-378*scale;y1=540-504*scale
    corners=np.int32([[(x0,y0),(x1,y1),(x1,1080-y1),(x0,1080-y0)]])
    raw=np.zeros((H,W),'uint8')
    cv.polylines(raw,[corners+[[[2,5]]]],True,134,8,cv.LINE_AA)
    wide=blur(raw,13)
    m=cv.addWeighted(blur(raw,1.7),.022,wide,.174,0)
    # Slightly darker near the foot of the screen and the right bevel.
    fade=smooth((X-700)/1346)*.61+smooth((Y-470)/450)*.33+.14
    delta=to8(m*(fade*level))
    screen=a[:,745:]
    screen[:]=cv.subtract(screen,cv.cvtColor(delta[:,745:],cv.COLOR_GRAY2BGR))
    rulings(a,scale,level)
    if f<study+17:
        defocus=curve(f,(first,1),(first+11,.4),(study+16,0))
        screen[:]=blend(screen,blur(screen,4.2),defocus*.95)

@lru_cache(maxsize=5)
def portrait_ink(index):
    wide=index in (1,3)
    x,y,w,h=[(886,119,538,637),(1242,81,624,720),(873,115,541,630),(1265,83,607,696)][index]
    x2=x+w;y2=y+h
    weight=mask(x,y,w,h,43)
    # The title, tag and small info card lie above the photographic leaf.
    if wide:
        weight*=1-mask(1119,191,310,273,35)
        weight*=1-mask(1090,591,274,276,42)
    else:
        weight*=1-mask(1272,185,264,307,31)
        weight*=1-mask(1281,519,250,261,51)
    return np.s_[y:y2,x:x2],weight[y:y2,x:x2].copy()

def photo(a,f):
    for i,(first,last) in enumerate([(2783,3014),(3434,3622),(3879,4173),(4452,4686)]):
        if first<=f<=last:break
    else:return
    roi,m=portrait_ink(i)
    left=a[roi]
    # Prismatic fringing on the portrait transfer. A small amount of silver
    # remains under the darkest tones.
    channels=cv.split(left)
    dx=[.754,.915,.737,.861][i]
    def move(q,x,y):
        return cv.warpAffine(q,np.float32([[1,0,x],[0,1,y]]),(q.shape[1],q.shape[0]),borderMode=cv.BORDER_REFLECT)
    b=cv.merge((move(channels[0],dx*.787,.042),move(channels[1],-dx*.663,.141),move(channels[2],dx*.545,-.21)))
    b=blur(b,[.675,.47,.426,.579][i])
    if i in (1,2):
        b=cv.addWeighted(b,1.16,blur(b,1.63),-.16,0)
    b=look(b,[0,48,88,154,229,255],[3,50,92,157,229,255],(.42,.51,.3))
    left[:]=blend(left,b,m*.822)

def archive(a,f):
    if f<2360:
        a=look(a,[0,38,90,149,190,226,236,255],[0,38,92,148,189,226,236,255])
        if f<1838 or f>2330:
            amt=curve(f,(1818,3.8),(1823,1.9),(1829,.8),(1834,0),(2344,0),(2350,.87),(2356,2.4),(2358,3.77),(2359,1.98))
            if amt>.35:
                a=blur(a,amt,.55)
    else:
        a=look(a,[0,18,52,116,168,200,224,236,255],[0,18,53,114,164,199,223,236,255],(1.04,.14,-.38))
        if f<2373:
            u=curve(f,(2360,.966),(2361,.668),(2362,.415),(2363,.283),(2365,.166),(2367,.064),(2373,0))
            grey=1.-.807*spot(1061,367,684,632)-.898*smooth((X-1482)/205)
            shadow=clip(grey)*u*cv.LUT(a[:,:,1],clip((U-122)/52.))
            a=wash(a,(181,187,192),shadow*.744)
            a=wash(a,(215,231,240),smooth((X-1441)/233)*u*.446)
            if f>=2365:
                # A narrow key light runs off the anchor pin as the rack arrives.
                a=wash(a,(239,242,247),spot(907,381,447,567)*.14)
        bench(a,f)
        photo(a,f)
        if 2477<=f<=2711:
            focus(a,990,161,806,711,2.13,49,.526)
            # Soft secondary exposure around the refraction of the
            # model. The black title and the sharp readout stay in front.
            region=a[202:838,1010:1799]
            fog=spot(1587,463,308,272)[202:838,1010:1799]
            fog=fog*cv.LUT(region[:,:,1],clip((U-100)/109))*.397
            fog*=mask(1010,202,789,636,61)[202:838,1010:1799]
            fog*=curve(f,(2477,0),(2495,1),(2701,1),(2711,.74))
            region[:]=wash(region,(240,245,250),fog)
            focus(a,1043,259,193,262,2.76,33,.656)
            focus(a,839,667,377,152,1.03,28,.584)
        if 3094<=f<=3368:
            focus(a,1111,265,509,474,1.43,58,.304)
            focus(a,1464,264,237,448,1.03,50,.37)
            focus(a,1040,281,202,210,2.92,32,.76)
            focus(a,1678,606,195,174,4.84,34,.862)
        if 4227<=f<=4370:
            focus(a,916,383,231,249,5.6,47,.93)
            focus(a,1087,350,168,88,6.7,45,.953)
            focus(a,831,664,217,162,2.5,28,.518)
        if 4212<=f<=4376:
            focus(a,1036,726,487,195,5.19,46,.931)
        elif 3090<=f<=3372:
            focus(a,1128,720,543,204,3.35,42,.572)
        if 4765<=f<=5214:
            focus(a,1035,450,751,486,.937,38,.295)
            focus(a,947,740,212,97,5.635,33,.832)
            focus(a,1266,272,383,146,2.73,34,.797)
    fan(a,f)
    if f<2360:
        # A single travelling slit softens the printed halftone.
        focus(a,620,-80,1153,1300,1.43,70,.32)
        if 1840<=f<2346:focus_card=a[624:819,1265:].copy()
    # Fine, high-contrast film at the index plane resolves more texture
    # than the portraits behind it. Avoid a uniform screen-space blur.
    soft=blur(a,.61 if f<2360 else .698)
    a[:,742:]=soft[:,742:]
    left=a[:,:742]
    left[:]=blend(blur(left,.431),soft[:,:742],smooth((X[:,:742]-662)/79.))
    if 1840<=f<2346:
        # Thin print on the credentials strip stays relatively sharp.
        card=a[624:819,1265:]
        w=mask(1240,625,750,194,22)[624:819,1265:]
        card[:]=blend(card,focus_card,w*.65)
    return a

@lru_cache(maxsize=1)
def vignette():
    a=clip(((X-978)/990)**4+((Y-524)/592)**4)
    return a,clip(.14+.695*a)

@lru_cache(maxsize=1)
def paper_falloff():
    # Cool in the lower left, the top and the far edge pick up a little
    # warmer light from the studio. The sleeve itself has a separate curve.
    return np.dstack([to8(2.4+1.4*(X/W)-Y/H*.47),
           to8(3.2*X/W+1.7*(1-Y/H)),
           to8(1.38*X/W+3.25*(1-Y/H))])

@lru_cache(maxsize=1)
def reflection():
    return (spot(731,684,219,111)+.49*spot(1312,616,214,129)+.17*spot(1417,451,105,132))[244:866,413:1490],spot(1025,484,116,95)[244:866,413:1490]

def bound(a,f):
    outer,m=vignette()
    a=cv.add(a,paper_falloff())
    a=cv.subtract(a,(1.,2.,1.,0.))
    if 5361<=f<5416:
        gain=curve(f,(5361,0.),(5375,.107),(5387,.125),(5396,.39),(5404,.185),(5416,0.))
        area=curve(f,(5361,1022),(5380,757),(5395,337),(5406,315))
        cx=curve(f,(5361,1883),(5387,1665),(5396,1345),(5406,1290))
        cy=curve(f,(5361,814),(5387,809),(5396,715),(5406,676))
        a=wash(a,(231,239,245),spot(cx,cy,area*.89,area*.88)*gain)
    if f<5399:
        strength=curve(f,(5176,.153),(5204,.178),(5213,.138),(5227,.04),(5234,.29),(5252,.033),(5263,.031),
                       (5287,.024),(5296,.019),(5314,.005),(5327,.092),(5344,.045),(5357,.044),(5372,.075),(5398,.003))
        t=curve(f,(5176,4.2),(5216,2.21),(5245,2.23),(5290,1.21),(5310,1.03),(5334,1.33),(5351,.938),(5372,.87),(5392,.792))
        a=blur(a,t)
        # The marked cases enter and leave the focal plane in the centre.
        fall=m*.861
        if 5280<f<5323:
            x=curve(f,(5281,396),(5294,553),(5302,732),(5312,689),(5321,325))
            y=curve(f,(5281,318),(5294,472),(5302,841),(5312,504),(5321,823))
            focus=spot(x,y,563,472)
            weight=curve(f,(5281,0),(5288,.74),(5295,.68),(5303,.89),(5315,.86),(5322,0))
            fall=blend(fall,1.-focus,weight)
        a=blend(a,blur(a,curve(f,(5298,13.9),(5309,6.1),(5316,6.5),(5331,8.3),(5346,4.2),(5370,3.3),(5398,1.88))),fall)
        exposure=cv.LUT(a[:,:,1],clip((238-U)/30.))
        a=wash(a,(227,237,246),strength*exposure)
        if 5185<f<5239:
            k=curve(f,(5185,0),(5210,.174),(5216,.218),(5229,.086),(5239,0))
            a=wash(a,(207,224,244),spot(1058,739,718,922)*k)
        if 5261<f<5284 or 5318<f<5395:
            # Warm key on the departing crowns, cooler on the floor.
            k=curve(f,(5261,0),(5278,.127),(5284,0),(5318,0),(5328,.242),(5335,.2),(5343,.149),(5356,.094),(5366,.042),(5384,.088),(5395,0))
            lamp=spot(994,220,1748,641)
            a=wash(a,(232,237,239),lamp*k)
        a=wash(a,(232,232,238),outer*.315)
        return halo(a,.071,196,12)
    carrier=a[244:866,413:1490]
    m0=np.interp(U,[0,50,125,154,181,204,226,236,255],[0,0,.38,.92,1,.84,.38,0,0]).astype('float32')
    w=cv.LUT(carrier[:,:,1],m0)
    key,crease=reflection()
    weight=curve(f,(5399,0),(5410,1))
    # Limit the warm correction to the stock. Service type, black leader
    # lines and the white label cutouts keep their own black/white points.
    cast=cv.LUT(carrier,to8(np.stack([U-2.93*m0,U-2.5*m0,U-2.91*m0],axis=1))[None])
    carrier[:]=blend(carrier,cast,weight)
    carrier[:]=wash(carrier,(232,234,239),clip(.203*key*w)*weight)
    carrier[:]=wash(carrier,(138,147,163),crease*w*.129*weight)
    if f>=5480:
        # Register above the depth of field on the horizontal graphics.
        for x,y,right,top in [(518,531,896,679),(1012,534,1415,569),(1240,262,1458,296)]:
            w[y-244:top-244,x-413:right-413]=0
    defocus=clip(w*1.14+.23*key)
    if f>=5480:
        defocus[w==0]=0
    carrier[:]=blend(carrier,blur(carrier,1.15),defocus*.432)
    return blur(a,.641)
