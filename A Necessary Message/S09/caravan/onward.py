"""Set the paired line of small type and the two red letter impressions.
The changing horizontal smears have their own exposures. Every red cel
holds only vermilion density and transparent holes.
"""
from rail import *
FIRST=3436
LAST=3484
LIVE=[n for n in range(FIRST,LAST+1) if n not in HOLDS]
WIDTH=309
LEFT=[121,105,99,95,91,89,86,86,84,82,80,79,77,76,75,74,73,72,71,70,69,68,68,67,66,65,65,64,63,63,62,62,61,60,59,58,58,57,55,54,53,52,50,48,46,43,40,35,22]
RIGHT=[39,51,56,59,61,63,65,65,67,68,69,71,72,73,74,75,76,76,77,78,78,79,80,81,81,82,83,83,84,85,86,86,86,87,88,89,90,91,92,93,95,96,98,100,102,105,109,114,129]
def phrase_x(n,side):
    j=n-FIRST
    return (1512+RIGHT[j] if side else LEFT[j])-22
def press():
    source=[]
    for n,f in grab(LIVE,crop=False):
        for side in (0,1):
            x0=phrase_x(n,side)
            if x0+WIDTH>1920:continue
            source.append(f[132+374:132+429,x0:x0+WIDTH,1].copy())
    stack=P(np.stack(source))
    q=np.percentile(stack,[45,78],axis=0)
    light=P(q[0]*.69+q[1]*.31)
    x,y=coords(*light.shape)
    cage=((x>15.)&(x<292.)&(y>17.)&(y<37.))
    ink=unit((228.-light)/111.)*cage
    ink=unit((ink-.058)/.91)
    # Empty word spaces must remain transparent even on a dark cloak.
    for l,r in ((42,55),(80,92),(132,144),(208,220),(288,WIDTH)):
        ink[:,l:r]=0.
    px=(ink>.083).astype(np.uint8)
    d=c.distanceTransform(1-px,c.DIST_L2,5)
    support=unit(1.-(.087*d)**1.42)
    paper=unit(1.-(.118*d)**2.)
    white=smooth((np.maximum(paper,.72*support)-.2)/.81)
    # Save the individual type and backing stencil for tactile edits.
    save(MATS/'keeps_moving_text.png',encode([93,102,122],ink))
    save(MATS/'keeps_moving_halo.png',matte(white))
    return ink,white,support
def ornaments(cam,mode):
    if mode:
        ink,white,support=press()
    else:
        ink=P(read(MATS/'keeps_moving_text.png')[:,:,3])/255.
        white=P(read(MATS/'keeps_moving_halo.png')[:,:,3])/255.
        support=blur(spread(white,3),1.75)
    for side in (0,1):
        label=['west','east'][side]
        def route(scale):
            return [[n,phrase_x(n,side),506,1.,scale(n),0.] for n in range(FIRST,LAST+1)]
        def pressure(n):return .44 if side and n<3461 else 1.
        tracks=route(pressure)
        typed=route(lambda n:1.)
        cam.put('keeps_'+label,121,encode([96,103,123],ink),typed)
        cam.put('keeps_coat_'+label,118,encode([229,235,246],white*.64),tracks)
        for n in LIVE:
            grain=field(n+233*side,white.shape)
            alpha=smooth((.63*support+.19*white+.36*grain-.35)/.18)*unit(2.6*support)
            alpha*=1.-.32*white
            x=phrase_x(n,side)
            cam.unique('keeps_fleck_'+label,119,n,encode([235,239,248],alpha),x,506,pressure(n))
def limits(n,side):
    if side==0:
        lo={3453:324,3454:89,3455:62,3456:38,3457:28,3458:16,3459:0}
        hi={3453:1014,3454:973,3455:953,3456:813,3457:788,3458:757,3459:729,3460:708,3465:682,3470:668,3484:663}
    else:
        lo={3460:861,3461:970,3462:988,3463:1070,3464:1104,3466:1156,3472:1195,3484:1211}
        hi={3460:1590,3461:1836,3462:1859,3463:1888,3464:1920}
    return int(nmap(n,lo)),int(nmap(n,hi))
def vermilion(n):
    green=nmap(n,{3453:110,3455:107,3460:106,3461:93,3464:92,3471:95,3476:98,3484:96})
    return P([73 if n<=3460 else 69,green,236])
def ink_alpha(pic,ground,n):
    target=vermilion(n)
    base=P(ground)
    seen=P(pic)
    ref=target[None,None,:]-base
    observed=seen-base
    den=np.sum(ref*ref,axis=2)
    a=unit(np.sum(ref*observed,axis=2)/np.maximum(35.,den))
    # Distinct red excess is needed over bright marble and white flames.
    red=seen[:,:,2]-seen[:,:,1]
    blue=seen[:,:,2]-seen[:,:,0]
    paint=smooth((red-7.)/46.)*smooth((blue-6.)/49.)
    # Dark caps may have little chroma at thin serifs.
    gate=smooth((seen[:,:,2]-47.)/54.)
    cap=unit((red+7.)/(target[2]-target[1]))
    confidence=unit((den-170.)/4210.)
    a=unit(1.024*a-.016)
    a*=np.minimum(1.,paint+.11*cap)*gate
    a=np.minimum(a,unit(cap*1.34))
    sure=confidence*a
    neighborhood=blur(sure,2.)/np.maximum(.025,blur(confidence,2.))
    # At the orange hem, red and orange are nearly coincident.
    a=a*confidence+neighborhood*(1.-confidence)
    alive=smooth((blur(a,1.75)-.016)/.093)
    glow=unit(a*1.018)*(.34+.66*alive)
    if n>=3477:
        glow=unit(glow*1.10)
    return glow
def typeset(cam):
    atlas=canvas(1)
    scene=show(['lace'])
    bottom=544
    top=241
    for n,frame in grab(range(3453,LAST+1),crop=False):
        if n in HOLDS:continue
        ground=display(1,n,atlas)
        for obj,pose in scene.byframe[n]:
            if obj['name'].startswith('lace_'):
                draw(ground,textures.get(obj['file']),pose,132)
        for side in (0,1):
            if side and n<3460:continue
            l,r=limits(n,side)
            source=frame[132+top:132+bottom,l:r]
            base=ground[top:bottom,l:r]
            amount=ink_alpha(source,base,n)
            # Centred type can be retimed independently of its silhouette.
            tint=vermilion(n)
            word=encode(tint,amount)
            name=('moving','forward')[side]
            cam.unique(name,106+side,n,word,l,132+top)
        if n%5==0:print('impressions',n,flush=True)
def onward(refit):
    cam=Board()
    ornaments(cam,refit)
    typeset(cam)
    cam.marked('onward')
    print('tracks',len(cam.layers),flush=True)
if __name__=='__main__':onward('--reuse' not in sys.argv)
