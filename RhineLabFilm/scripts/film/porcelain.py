"""Display-referred soft focus and light leaks for the physical library.
The mechanism, glass, moving focus and exposure integration are in Cycles.
The lettering is added after the optics, in a separate screen pass."""
from lens import *
def skylight(im,f):
    if f<=681:
        # A band of pale light leaves the gate diagonally on the cut.
        half=curve(f,(673,-.049),(674,-.011),(675,.066),(676,.128),(677,.197),(678,.352),(679,.701),(680,1.012),(681,1.49))
        a=smooth((X*.000418-Y*.000641-half+.657)/1.184)
        level=curve(f,(673,1),(674,1),(675,1),(676,.911),(677,.844),(678,.746),(679,.641),(680,.496),(681,.0))
        im=wash(im,(251,252,252),a*.915*level)
    return im
def diffusion(im,f):
    a=curve(f,(673,.35),(675,.45),(676,1.48),(678,.92),(680,.76),(682,.8),(687,.74),
            (692,1.03),(695,1.25),(697,1.38),(699,1.17),(701,1.32),(702,1.17),
            (705,1.07),(709,.69),(715,.52),(720,.55),(725,.9),(729,.68),(737,.76),
            (740,1.16),(744,1.59),(748,1.16),(755,.71),(765,.52),(784,.477),(824,.49),
            (836,.51),(855,.42),(962,.37),(969,.34))
    im=blur(im,a)
    veil=curve(f,(673,.047),(678,.128),(682,.133),(691,.118),(696,.177),(699,.224),
         (701,.282),(705,.147),(710,.092),(720,.088),(730,.174),(736,.16),(744,.214),
         (752,.178),(765,.132),(774,.109),(820,.113),(836,.086),(954,.064),(971,.034),(991,.016))
    b=blur(im,8.34)
    matte=cv.LUT(im[:,:,1],(.43+.57*clip((U-119)/59)).astype('float32'))*veil
    im=blend(im,b,matte)
    if 675<f<779:
        horiz=((X-938)/939)**4
        vert=((Y-540)/568)**4
        haze=clip(horiz*.97+vert+smooth((Y-528)/501)*curve(f,(679,.04),(694,.092),
             (704,.32),(710,.04),(718,.079),(724,.67),(731,.113),(738,.21),(742,.63),
             (749,.4),(757,.07),(765,.016)))
        peak=curve(f,(676,.327),(680,.6),(689,.597),(695,.91),(699,1.),(705,.823),
            (711,.61),(719,.656),(725,.928),(731,.747),(735,.777),(740,.963),
            (748,.782),(759,.728),(767,.473),(779,.0))
        im=blend(im,blur(im,5.21),clip(haze*peak))
    return im
def filament(im,f):
    if f<716 or f>984:return im
    # Reflection of the lamp crosses the corner of a case. The glow over
    # the air gap below the lifted cartridge remains after the case stops.
    if f<764:
        x=curve(f,(716,-84),(719,64),(722,141),(724,246),(726,316),(728,378),
            (730,432),(732,544),(734,586),(737,639),(739,692),(740,745),
            (742,495),(744,578),(746,643),(749,719),(752,797),(755,789),(757,856),(764,846))
        y=curve(f,(717,516),(731,461),(738,395),(741,381),(742,588),(745,513),(753,403),(764,407))
        glow=spot(x,y,179,163)*.153+spot(x-255,y+307,216,211)*.092
        glow*=curve(f,(716,0),(722,.92),(729,.85),(737,.96),(744,.48),(755,.94),(764,0))
        im=wash(im,(157,218,255),glow)
    if f>=750:
        x=curve(f,(750,768),(756,855),(761,846),(765,812),(767,768),
            (771,656),(774,594),(779,563),(787,559),(818,553),(825,545),(830,524),
            (837,481),(848,445),(943,442),(952,458),(959,536),(981,628))
        y=curve(f,(750,471),(761,422),(767,442),(771,477),(776,514),(784,552),(813,551),
            (822,614),(826,689),(831,807),(836,915),(842,971),(852,1019),(945,1001),
            (958,945),(978,858))
        hot=curve(f,(750,0),(762,.143),(770,.148),(781,.155),(818,.157),(824,.214),(833,.213),
            (838,.187),(848,.133),(945,.117),(959,.132),(969,.057),(984,.0))
        im=wash(im,(151,214,253),hot*spot(x,y,123,175))
        narrow=curve(f,(752,0),(773,.206),(787,.339),(819,.291),(826,.21),(840,.037),(849,0))
        if narrow:im=wash(im,(143,201,250),narrow*spot(x-1,y-20,46,122))
    return im
def stock_response(im,f):
    # The material on the unlit side reads considerably warmer and
    # redder in the shoulder of the print. Protect paper white.
    contrast=curve(f,(673,.0),(677,.161),(680,.173),(686,.168),(691,.143),
        (695,.257),(698,.274),(702,.079),(708,.212),(715,.243),(720,.179),
        (725,.116),(729,.094),(735,.192),(739,.148),(745,.096),
        (751,.0),(757,-.025),(770,-.021),(783,.024),(818,.012),(833,.075),
        (845,.014),(946,.012),(976,.011),(989,.0),(1024,.0))
    pivot=curve(f,(673,193),(685,207),(690,200),(696,190),(701,201),
        (712,201),(725,204),(738,204),(744,200),(759,182),(824,181),
        (843,203),(952,205),(980,205),(1004,204))
    compensation=curve(f,(673,0),(677,-.7),(680,8),(682,6),(684,.0),
        (686,.3),(690,4.2),(693,7.5),(696,4.38),(699,-1.9),(701,-3.72),(705,-4.79),(709,2.32),(718,1.41),
        (727,.6),(739,.33),(745,-.98),(768,.78),(778,.54),(789,-.6),(812,-.57),
        (823,-.8),(828,-1.28),(836,1.16),(846,1.27),(952,1.49),(970,-.63),
        (978,-1.72),(991,.75),(1012,1.08),(1024,.07))
    warm=curve(f,(673,.0),(680,.6),(697,1.54),(705,1.21),(716,1.282),
        (731,1.25),(741,.783),(753,.362),(767,.293),(786,.438),(820,.17),
        (837,.463),(941,.38),(960,.17),(976,.09),(1000,.24))
    stops=np.float32([0,65,98,131,159,178,192,203,212,219,226,229,237,246,255])
    factor=np.float32([0,.435,.684,.829,.929,1.,1.,1.,1.,.70,.315,0,.232,.13,.0])
    weights=np.float32([0,.61,.85,.92,1.,1.,1.,1.,.874,.58,.32,0,.39,.28,.0])
    pulse=(stops-pivot)*contrast*factor+compensation*weights
    tone=np.interp(U,stops,stops+pulse)
    im=cv.LUT(im,to8(tone))
    color=cv.LUT(im[:,:,1],np.interp(U,stops,weights*warm).astype('float32'))
    # A warmer toe and fine, pink cast. The sky retains its ivory colour.
    b,g,r=cv.split(im)
    b=to8(b-color*(1.66-contrast*4.05))
    r=to8(r+color*(2.4-contrast*4.45))
    return cv.merge((b,g,r))

def spill(im,f):
    if 685<=f<=709:
        # Broad travelling pool from the top left. It blanches the
        # white tabs and diffuses only the edges not yet at the focus.
        x=curve(f,(685,340),(690,213),(695,188),(697,213),(699,365),
                (701,508),(703,796),(705,994),(707,1290),(709,1432))
        y=curve(f,(685,302),(692,199),(696,172),(698,221),(700,375),(702,618),
                (705,803),(709,909))
        level=curve(f,(685,.0),(690,.042),(694,.187),(696,.377),(699,.497),
                    (701,.63),(703,.412),(705,.29),(707,.14),(709,0))
        glow=level*spot(x,y,757,530)
        if f<=705:
            im=blend(im,blur(im,6.37),glow*1.16)
        im=wash(im,(213,223,235),glow)
    if 736<=f<=786:
        # Angle of the rear rail below the legend.
        mix=curve(f,(736,0),(744,.166),(754,.117),(767,.091),(777,.089),(786,0))
        im=wash(im,(219,223,230),mix*spot(362.,401.,684.,514.))
    return im
def daylight(im,f):
    im=skylight(im,f)
    im=diffusion(im,f)
    im=filament(im,f)
    im=stock_response(im,f)
    im=spill(im,f)
    return im
def finish_shelves(f):
    from finish import HUD,CUES,caption
    a=cv.imread(str(ROOT/f'cache/stage/{f:04d}.png'))
    if a is None or a.shape[:2]!=(1080,1920):raise ValueError(f)
    a=daylight(a,f)
    k=max(i for i in HUD if i<=f)
    overlay=cv.imread(str(ROOT/f'cache/hud/{k:04d}.png'),cv.IMREAD_UNCHANGED)
    a=blur(over(a,overlay),.36)
    if f in CUES:
        region,remaining,ink=caption(CUES[f])
        a[region]=np.rint(a[region]*remaining+ink)
    return a
