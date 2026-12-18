"""Dust, peripheral defocus, loose registration and vertical transport errors."""
from lens import *

@lru_cache(maxsize=1)
def margins():
    return (smooth((243-X)/245),smooth((X-1675)/240),
            spot(-21,807,198,195),spot(1950,902,131,169))
def drag(a,f):
    rng=np.random.default_rng(f)
    # Each line of the gate is read out on a slightly different clock.
    s=[1,3,6,25,41,31,23][f-7432]
    noise=cv.resize(rng.standard_normal((36,1129),dtype='float32'),(W,H),interpolation=cv.INTER_CUBIC)
    jitter=cv.resize(rng.standard_normal((35,5),dtype='float32'),(W,H),interpolation=cv.INTER_CUBIC)
    line=cv.resize(rng.standard_normal((1080,1),dtype='float32'),(W,H))
    bend=np.cos(Y*.021+f*.9)
    y=Y+s*(noise*.632+rng.standard_normal((1,W),dtype='float32')*.311+jitter*.55+bend*.41)
    x=X+line*s*.12+np.sin(Y*.047+f)*s*.21
    # A small white ridge builds up on the transfer gate.
    strength=[.03,.084,.145,.249,.479,.69,.73][f-7432]
    g=blur(a,1,10.71)
    b=remap(blend(a,g,strength*.713),x,y)
    highlights=cv.LUT(b[:,:,1],to8(np.interp(U,[0,8,24,77,202,255],[0,2,33,73,115,0])))
    b=cv.addWeighted(b,1,cv.cvtColor(highlights,cv.COLOR_GRAY2BGR),strength*1.41,0)
    glass=np.maximum(0,jitter+line*.33+.886*noise+.177)
    plume=spot(1219,619,645,228)*(1.-.32*np.sin(Y*.031+f))
    ember=spot(268,657,175,304)
    light=(glass*43+plume*(125+line*9+noise*31)+ember*70)*strength**2.14
    green=to8(light)
    glow=cv.merge((green,to8(light*1.05),green))
    b=cv.add(b,glow)
    bright=curve(f,(7432,.021),(7434,.06),(7436,.21),(7438,.49))
    b=cv.addWeighted(b,1.02,blur(b,1.12,18.3),bright,0)
    return gate(b,96 if f in (7436,7437) else 145,969 if f in (7436,7437) else 938)

def incident(a,f):
    left,right,lower,upper=margins()
    # The narrow depth of field affects the left and right rails only.
    for region,w,sign in [(np.s_[:,0:286],left[:,:286],-1),(np.s_[:,1644:],right[:,1644:],1)]:
        tile=a[region]
        q=rgb(tile,w*sign*6.1)
        q=blend(q,blur(q,7.81),w*.928)
        tile[:]=q
    if f>=7200:
        u=curve(f,(7200,1514),(7202,1507),(7254,1429),(7279,1388),(7374,1301),(7420,1217),(7438,1182))
        focus(a,u-33,595,325,156,7.02,34,.962)
    if f>=7396:
        q=spot(549,711,21+267*curve(f,(7396,0),(7401,1)),194)*.147
        a=wash(a,(117,109,105),q*cv.LUT(a[:,:,1],clip((175-U)/98.)))
    a=look(a,[0,4,9,32,84,174,217,255],[0,1,6,32,86,182,227,255])
    a=blur(a,.74)
    # Keep the chromatic glints of the lid at the bottom corners.
    foot=lower*curve(f,(7017,.07),(7044,.19),(7104,.105),(7202,.058),(7280,.03),(7437,.17))
    foot+=upper*curve(f,(7017,.096),(7072,.041),(7118,.02),(7202,.115),(7278,.076),(7384,.018),(7438,.14))
    a=wash(a,(254,242,246),foot)
    a=grain(a,f,3.065)
    if f in (7116,7117,7118,7119):
        strength=[.49,.08,1,.09][f-7116]
        dust=np.random.default_rng(f).standard_normal((H,1),dtype=np.float32)
        a=cv.add(a,cv.cvtColor(to8(spot(1174,621,293,208)*(118.+dust*19)*strength),cv.COLOR_GRAY2BGR))
        a=cv.convertScaleAbs(a,alpha=[.997,.92,.861,.92][f-7116])
    if f>=7432:return drag(a,f)
    return gate(a)

@lru_cache(maxsize=1)
def flow():
    # Two decorrelated stream functions. Rotate the gradient to make a
    # divergence-free velocity field and accumulate several bands of detail.
    rng=np.random.default_rng(30149)
    vals=[]
    for i in range(2):
        x=np.zeros((894,970),np.float32);y=x.copy()
        for n,w in [(9,7.23),(19,4.8),(34,2.5),(70,1.45),(152,.763)]:
            field=cv.resize(rng.standard_normal((n,n),dtype='float32'),(970,894),interpolation=cv.INTER_CUBIC)
            dy,dx=np.gradient(field)
            scale=w/np.std(dx)
            x+=dy*scale;y-=dx*scale
        vals.append((x,y))
    return vals

def agitation(tile,f):
    (u0,v0),(u1,v1)=flow()
    h,w=tile.shape[:2]
    phi=curve(f,(7120,-1.04),(7124,-.749),(7127,-.55),(7132,-.325),(7149,.069),(7201,.392),(7281,.477),(7329,.75),(7373,.97))
    # Restrict fluid motion to the inside of the glass.
    w0=(970-w)//2;h0=59-int(45*phi)
    k=np.s_[h0:h0+h,w0:w0+w]
    x=X[:,:w];y=Y[:h,:]
    weight=smooth((np.minimum(x,w-x)-6)/105)*smooth((np.minimum(y,h-y)+14)/87)
    weight*=curve(f,(7120,.204),(7125,.576),(7128,.769),(7139,.897),(7154,.993),(7196,.927),(7306,.809),(7307,.596))
    dx=(u0[k]*cos(phi)+u1[k]*sin(phi))*weight
    dy=(v0[k]*cos(phi)+v1[k]*sin(phi))*weight
    dist=remap(tile,x+dx,y+dy)
    bleed=remap(tile,x+dx*1.206+4,y+dy*1.47-3.5)
    return blur(blend(dist,bleed,.337),1.28)
@lru_cache(maxsize=1)
def silver():
    imgs=[]
    for n in ['dry','etching','foam']:
        imgs.append(cv.imread(str(ROOT/'assets/film/surfaces'/f'{n}.png'),0))
    return tuple(imgs)

def papergrain(b,f,negative):
    h,w=b.shape[:2]
    dry,etch,foam=silver()
    alpha=cv.resize(etch,(w,h)).astype('float32')/255.
    streak=cv.resize(dry,(w,h)).astype('float32')/255.
    drops=cv.resize(foam,(w//2,h),interpolation=cv.INTER_CUBIC).astype('float32')/255.
    x=X[:,:w];y=Y[:h]
    edge=clip(np.abs((x-w*.48)/(w*.5))**3)
    backlight=.027+edge*.39
    m=streak*backlight+alpha*edge*.267
    if negative:
        m+=alpha*.21+streak*.22
        m[:,:w//2]+=drops*.54
    else:
        m[:,:w//2]+=drops*.29
        m*=.67+.33*np.cos(y*.009)
    # Faint pinholes on the refracting wall and under the brush.
    return wash(b,(252,251,255),clip(m))

def smear(tile,f,strength):
    h,w=tile.shape[:2]
    x=X[:,:w];y=Y[:h]
    rng=np.random.default_rng(f)
    noise=cv.resize(rng.standard_normal((h//2,1),dtype='float32'),(1,h),interpolation=cv.INTER_CUBIC)
    slow=cv.resize(rng.standard_normal((13,1),dtype='float32'),(1,h),interpolation=cv.INTER_CUBIC)
    fade=clip(.68-.48*np.sin(y*.021+f)+.276*slow)
    u=(x-(w*.457))*(1.-strength*fade*.72)+(w*.457)
    u+=strength*(noise*61+slow*139)
    a=remap(tile,u,y)
    q=blend(a,blur(a,46,.35),fade*(.37*strength))
    return blend(tile,q,.693 if strength>.24 else .821)

def dye(a,f):
    width=int(round(curve(f,(7120,748),(7141,758),(7180,779),(7201,790),(7280,828),(7306,841),(7312,841),(7373,872))))
    roi=np.s_[162:932,960-width//2:960+(width+1)//2]
    raw=a[roi]
    neg=f in (7299,7300) or f>=7307
    b=agitation(raw,f)
    if neg:
        b=look(b,[0,37,89,136,184,221,255],[0,16,65,124,177,235,255])
        b=blend(b,blur(b,7.26),.21)
        if f<7307:b=look(b,[0,119,222,255],[0,62,184,230],(3,-1,9))
    else:
        # Scatter the red component across the filaments instead of treating
        # the outer surface of the dye as a hard diffuse solid.
        red=cv.subtract(b[:,:,2],b[:,:,1])
        core=cv.LUT(red,clip((U-9)/136))
        b=look(b,[0,8,18,46,80,118,174,208,232,255],[0,3,10,27,66,126,183,220,236,254],(2,-1,0))
        w=curve(f,(7120,0),(7125,.064),(7130,.154),(7142,.36),(7160,.43),(7286,.522),(7306,.49))
        scatter=blur(red,16.83)
        c,g,r=cv.split(b)
        r=blend(r,cv.addWeighted(r,1.04,scatter,w*.334,-13),core)
        r=blend(r,g,cv.LUT(red,clip((59-U)/54))*.622)
        r=blend(r,blur(r,13),core*.362)
        c=cv.add(c,cv.multiply(scatter,.071))
        b=cv.merge((c,g,r))
        b=wash(b,(17,2,7),smooth((Y[:770]-541)/188)*.748*curve(f,(7125,0),(7128,1),(7138,.98),(7167,.78),(7280,.731)))
        if 7280<=f<=7306:
            b=look(b,[0,63,122,161,214,255],[1,82,159,196,239,255])
    if not neg:
        x=X[:,:width]/width;y=Y[:770]/770
        # Thicker leading streak. Its edge absorbs most of the green light.
        center=curve(f,(7123,0),(7126,.52),(7134,.67),(7152,.55),(7192,.397),(7307,.29))
        line=np.exp(-((x-.457-.083*np.sin(8.71*y))**2/.018+(y-.451)**2/.083))
        a0=clip((b[:,:,2].astype('float32')-b[:,:,1])/42.)
        b=wash(b,(12,0,9),line*center*a0)
        left=smooth((.295-x)/.237)
        b=wash(b,(96,94,93),left*.273)
    b=papergrain(b,f,neg)
    b=grain(b,f,8.5 if neg else 6.25)
    if f in (7296,7297):
        b=wash(b,(169,161,162),.19 if f==7296 else .35)
    if 7301<=f<=7306:
        x=X[:,:width];y=Y[:770]
        b=remap(b,x+16*np.sin(y*.023+f)*np.exp(-y/198),y)
    if f in (7298,7302):
        shift=522 if f==7302 else 535
        h,w=b.shape[:2]
        rotated=np.roll(a,shift,axis=0)[roi].copy()
        d=shift-310
        rotated[:d]=b[-d:]
        rotated[shift:]=b[:h-shift]
        if f==7298:
            rotated[d:shift]=cv.cvtColor(cv.convertScaleAbs(cv.bitwise_not(cv.cvtColor(b[d:shift],cv.COLOR_BGR2GRAY)),alpha=.239),cv.COLOR_GRAY2BGR)
            rotated[:d]=blend(rotated[:d],cv.cvtColor(cv.cvtColor(rotated[:d],cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR),.54)
        b=rotated
    smear_frames={7197:.083,7198:.48,7199:1.01,7200:.42,7201:.115,7280:.967,7281:.636,7282:.216,7283:.116,7284:.05}
    if f in smear_frames:b=smear(b,f,smear_frames[f])
    if f in (7197,7200,7201,7280):
        b=cv.convertScaleAbs(b,alpha={7197:.92,7200:.58,7201:.244,7280:.243}[f])
    if 7321<=f<=7373:
        x=X[:,roi[1]];y=Y[162:932]
        g0=smooth((x-676)/239)*smooth((1280-x)/258)
        d=(y-846)+.569*(x-481)-12*np.sin(x*.024+f*.022)
        q0=np.exp(-d*d/173.)*g0*curve(f,(7321,0),(7332,.88),(7340,.73),(7357,.16))
        b=wash(b,(9,6,8),q0)
    if f>=7337:
        # Preserve the hard pressure mark on the outside of the glass.
        line=np.abs((Y[162:932]-846)+.569*(X[:,roi[1]]-481))
        b=blend(b,raw,clip(3.4-line))
    a[roi]=b
    return gate(a)
