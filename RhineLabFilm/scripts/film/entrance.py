"""Optical corrections for the first reel, arrival whip and directory."""
from lens import *
from timeline import FOYER_FOLDS
def reels(a,f):
    # A soft veil over the near-normal glass, then a crisp silhouette
    # against the turning grating. All shadows and ruling are in the scene.
    sigma=curve(f,(1025,.527),(1047,.541),(1096,.488),(1122,.614),(1156,.711),(1208,.673),(1302,.605),(1306,.93),(1309,2.73))
    a=blur(a,sigma)
    if f<1130:
        a=blend(a,blur(a,5.25),curve(f,(1025,.063),(1060,.073),(1099,.104),(1118,.069),(1130,0)))
    # The focus is set on the silver lip. Detail viewed through the
    # milky acrylic has a much wider point-spread function than the ruling
    # behind it. A narrow ridge in the highlights stays in focus.
    a=glass_focus(a,f)
    if f>=1303:
        k=f-1303
        a=excursion(a,923,587,[.003,.007,.014,.024,.043,.074,.154][k],9 if k<4 else 15)
    return a
def glass_focus(a,f):
    if f>=1307:return a
    u=curve(f,(1025,0),(1053,.65),(1068,.82),(1098,.75),(1114,1),(1137,.84),(1204,.7),(1290,.85),(1302,.74),(1307,.12))
    l=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
    mean=blur(l,4.63)
    # Compute the local optical depth and preserve isolated highlights on
    # the rims. Only the unveiled mechanism remains after the withdrawal.
    smooth_mask=cv.LUT(mean,smooth((213.-U)/48))
    if f<1059:
        left=curve(f,(1025,624),(1031,573),(1038,526),(1045,415),(1055,310))
        y=curve(f,(1025,380),(1031,402),(1038,293),(1045,253),(1058,86))
        smooth_mask*=mask(left,y,1701-left,1016-y,68)
    spec=cv.subtract(l,mean)
    smooth_mask*=cv.LUT(spec,(1.-.88*smooth((U-9)/38)))
    amp=curve(f,(1025,.18),(1045,.197),(1068,.279),(1115,.353),(1136,.318),(1197,.24),(1296,.295))
    a=blend(a,blur(a,1.75+1.36*u),smooth_mask*amp)
    # Weak internal diffusion and broad reflections in the angled acetate.
    if f>1089:
        a=blend(a,blur(a,7.11),smooth_mask*curve(f,(1089,0),(1116,.138),(1166,.063),(1302,.087)))
    return a

@lru_cache(maxsize=1)
def fadeout():
    # Soft optical corners, darkened upper plate and a hazy return along
    # the base of the right wall. Luminance modifiers for the glass.
    left=spot(285,656,393,346)
    top=spot(1147,50,705,219)
    low=spot(1547,1090,467,158)
    return left,top,low

def corridor(a,f):
    if f==1310:
        a=excursion(a,1049,519,.428,32)
        a=blur(a,8.7,4.31)
        a=look(a,[0,137,177,204,222,246,255],[0,132,172,201,216,246,252],(-1,1,2))
        a=wash(a,(64,159,233),spot(823,192,115,386)*.272)
        return wash(a,(215,225,237),spot(1838,460,370,776)*.273)
    if f<1326:
        l,r,t,b=FOYER_FOLDS[f-1311]
        a=remap(a,np.clip(X,l,r)*2-X,np.clip(Y,t,b)*2-Y)
        # A thin line in the optically folded edge of the first cove.
        if f<=1316:
            density=curve(f,(1311,.49),(1312,.42),(1313,.32),(1315,.21),(1316,.065))
            a=wash(a,(48,45,46),spot(l,257,1.29+(l/17),321)*density)
    a=look(a,[0,46,112,162,181,194,203,214,231,244,255],[0,40,107,158,178,192,201,213,230,243,254],(-.33,0,-.61))
    left,top,low=fadeout()
    a=blend(a,blur(a,4.2),clip(.42*top+.14*left+.63*low))
    a=cv.subtract(a,cv.cvtColor(to8(top*2.83+left*1.71),cv.COLOR_GRAY2BGR))
    # Small wide-angle bloom varies across the focal plane. Preserve
    # a sharply drawn centre while flaring the transparent edges.
    a=blur(a,.855)
    a=halo(a,.064,188,16)
    if f<=1325:
        exposure=curve(f,(1311,.032),(1312,.024),(1313,.019),(1315,.014),(1318,.007),(1323,.002),(1325,.0))
        a=excursion(a,990,533,exposure,13)
    drift=(f-1326)/162.
    # Off-axis light spills from the glass surround of the doorway.
    # The acrylic return and the stone below it remain soft in reflection.
    x0=1630-95*drift
    spill=spot(1038-73*drift,438,41,291)
    flare=spot(845-208*drift,176,201,227)
    light=spot(1689-119*drift,303,336,323)
    rim=spot(x0+128,698,187,164)
    h=spot(1054-97*drift,730,147,148)
    a=blend(a,blur(a,6.8),clip(.42*spill+.31*flare+.268*light+.278*rim+.43*h))
    floor=smooth((Y-779)/77)*smooth((X-842+drift*108)/121)*smooth((1736-X-drift*102)/118)
    a=blend(a,blur(a,2.41,8.28),floor*.583)
    a=cv.addWeighted(a,1.,cv.cvtColor(to8(128+spill*1.4+flare*2.6-light*10-rim*9.6-h*1.78),cv.COLOR_GRAY2BGR),1.,-128.)
    focus(a,1365,767,473,369,8.4,122,.171)
    a=grain(a,f,1.28)
    return a

# Inverse projection of the tilting control card. Scale, radial coefficient,
# exponent, azimuth, aperture shift, and lens-axis offset in 128-pixel units.
LENS=[
 (.9315,.75583,.50079,-.00678,-.09405,.05326,.05071,-.0014),
 (.9784,.72185,.50422,-.07072,-.04766,.05287,.00334,.01609),
 (1.00055,.56397,.50248,-.07077,-.00981,.0574,-.00095,.01664),
 (1.0117,.41631,.48767,-.04874,.02717,.06808,-.00212,.01571),
 (1.0147,.29091,.47145,-.01086,.02988,.07229,-.00381,.01855),
 (1.04784,.35306,.29684,-.00491,.02211,.07726,-.01435,.01785),
 (1.02308,.2652,.26,-.00281,.02257,.05677,-.02149,.02702),
 (1.01047,.10411,.40502,.00033,.02097,.03775,-.03373,-.00601),
 (1.00075,.06484,.44524,-.00102,.01679,.01765,-.06484,-.00286),
 (1.00229,.04332,.46558,-.00145,.01667,.01243,-.07314,-.01172),
 (1.00355,.02989,.48673,.00017,.01516,.00865,-.08549,-.03028)]
def directory(a,f):
    if f<1510:
        if f<1500:sc,k,e,r,tx,ty,ox,oy=LENS[f-1489]
        else:
            z=((1510-f)/11)**3
            sc,k,e,r,tx,ty,ox,oy=1+.00355*z,.02989*z,.49,0,.01516*z,.0086*z,-.0855*z,-.0303*z
        x=X-959.5-128*ox;y=Y-539.5-128*oy
        scale=sc/(1+k*(x*x+y*y)/52900)**e
        u=(x*cos(r)-y*sin(r))*scale+128*(tx+ox)+959.5
        v=(x*sin(r)+y*cos(r))*scale+128*(ty+oy)+539.5
        a=remap(a,u,v,linear=cv.INTER_CUBIC)
        if f<1495:
            a=excursion(a,960,540,[.047,.04,.025,.018,.01,.006][f-1489],9)
    a=look(a,[0,42,120,184,229,255],[0,43,121,189,229,255],(-.6,0,-.82))
    a=blur(a,curve(f,(1489,2.8),(1492,1.25),(1495,.92),(1511,.61)))
    if f>=1503:
        depth=clip((((X-961)/733)**2+((Y-545)/389)**2)*.329-.012)
        a=blend(a,blur(a,2.63),depth)
    return a
