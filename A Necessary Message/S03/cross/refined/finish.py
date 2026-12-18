"""Create new pressure maps plus separate blue-charcoal ink,
ivory bristle and diffuse paper reflection. The underlying moving
drawings are still the original project stacks."""
from measure import *
BRUSH=D/'brush'
BRUSH.mkdir(exist_ok=True)
TONE=(114,49)
def coverage(n):
    if n>1110:return None
    a=P(read(MAP/f'pressure_{n}.png'))/255.
    x,y,u,v=axes()
    if 1101<=n<=1106:
        reach=advance(n,{1101:1922,1102:1627,1103:1268,1104:1073,1105:942,1106:744})
        arrived=soft((u-reach+12.)/103.)*soft((v-1021.)/69.)
        # Prevent the old lyric from reappearing in dry flecks where
        # charcoal has already sealed the backing.
        a=np.maximum(a,.99*arrived)
        if n>=1103:
            iris=soft((x-1318.)/53.)*soft((1566.-x)/61.)*soft((y-238.)/40.)*soft((414.-y)/27.)
            contact=soft((v-976.)/63.)
            a=a+(np.minimum(a,.05+contact)-a)*iris
        if n>=1105:
            # A strip from the receding end of the first wide diagonal
            # remains white across the chest and below the rising flag.
            lo=soft((v-947.)/33.)*soft((796.-u)/232.)
            a=np.maximum(a,.97*lo)
    if n>=1107:
        sealed=soft((v-776.)/282.)*soft((x-1093.)/90.)
        a=np.maximum(a,.993*sealed)
        if n==1107:
            silk=soft((x-280.)/94.)*soft((633.-x)/123.)*soft((264.-y)/105.)
            a=a*(1.-.65*silk)
    return unit(a)
def grade(n,ref,scene,stamp):
    # An exposure field, with one value per roughly 17 x 17 patch.
    # Reduce the contribution of isolated ink specks before fitting.
    d=P(ref)-P(scene)
    s=resize(d,TONE)
    shade=blur(s,.81)
    rough=abs(d-enlarge(shade,SHAPE))
    w=1./(1.+np.square(rough/51.))
    tint=blur(resize(d*w,TONE),.63)/(.025+blur(resize(w,TONE),.63))
    tint=.64*tint+.36*shade
    x,y,u,v=axes()
    if n<1107:
        core=unit(resize(stamp,TONE))
        mask=soft(blur(core,1.13)*6.2)
        # A weak chalk fall-off travels in front of the upper edge.
        head=soft((n-1101.)/5.)*soft((278.-y)/166.)*soft((x-263.)/407.)
        mask=np.maximum(mask,resize(head,TONE)*.55)
    else:
        mask=np.ones((TONE[1],TONE[0]),np.float32)
        if n>=1114:mask*=soft((1119.-n)/4.7)
    tint=np.clip(tint,-46.,51.)*mask[:,:,None]
    # Construct a transparent gauge so its opacity stays editable.
    avg=resize(P(scene),TONE)
    power=np.maximum(tint/np.maximum(15.,255.-avg),-tint/np.maximum(15.,avg)).max(2)
    strength=unit(power*1.09+.002*mask)
    tint=avg+tint/np.maximum(.002,strength[:,:,None])
    colour=unit(enlarge(tint/255.,(480,204)))
    alpha=unit(enlarge(strength,(480,204)))
    tex=u8(255.*np.dstack([colour,alpha]))
    return c.copyMakeBorder(tex,1,1,1,1,c.BORDER_REPLICATE)
def paper_grain(n,ref,scene,stamp):
    # A common dry brush cavity is nearly neutral white. Only orientated,
    # local positive ridges in the six brush corridors can receive ivory.
    x,y,u,v=axes()
    orig=P(grey(ref))
    have=P(grey(scene))
    ridge=orig-blur(orig,3.2)
    pulse=unit((ridge-5.)/33.)
    peak=unit((orig-have-7.)/np.maximum(34.,246.-have))
    hot=peak*pulse
    # Keep short left-to-right filaments. Adjacent flecks are modulated
    # by existing tooth marks so the lift does not paint whole letters.
    l=c.remap(hot,x-.94,y+.54,c.INTER_LINEAR)
    r=c.remap(hot,x+.94,y-.54,c.INTER_LINEAR)
    hot=hot*(.56+.44*unit(2.8*(l+r)))
    if n<1107:
        mark=soft((v-785.)/91.)*soft((u-240.)/289.)
        if n<1105:mark=soft((v-986.)/102.)
        mark*=soft(stamp*2.3)
    else:
        left=soft((905.-v)/293.)*soft((1352.-u)/347.)
        line=soft((v-690.)/207.)*soft((u-594.)/255.)
        mark=np.maximum(left,line)
        mark*=1.-soft((n-1112.)/6.)
        if n>=1111:
            edge=advance(n,{1111:1504,1113:1266,1115:973,1116:641,1118:80})
            mark*=1.-soft((x-edge+99.)/241.)*soft((y-341.)/190.)
    hot*=mark
    hot=np.minimum(.72,hot*.89)
    # Discard dust below a single eighth of an exposure stop.
    alpha=np.rint(hot*30.)/30.
    return u8(255.*alpha)
def refine(n,ref):
    a=old(n);b=now(n)
    ink,dry=paper(n)
    area=coverage(n)
    # The first stroke is held for two exposures.
    out,pig,coef=combine(n,a,b,ink,P(dry)/255.,area)
    if n>1110:area=np.ones(dry.shape,np.float32)
    fracture=paper_grain(n,ref,out,area)
    card=np.zeros((*dry.shape,4),np.uint8)
    card[:,:,:3]=(238,241,243)
    card[:,:,3]=fracture
    over(out,card)
    tint=grade(n,ref,out,area)
    draw(out,tint,(-5.5,-129.5,4.,1.,0.),132)
    return out,pig,coef,fracture,tint
def inspect_one(n,ref,art):
    base=previous(n)
    def report(img):
        d=c.absdiff(ref,img)
        return [d.mean(),d[:,960:].mean(),d[196:459,1184:1565].mean(),luma(img).mean()]
    print(n,'before/after: full,right,iris,Y',np.round([*report(base),*report(art),luma(ref).mean()],2),flush=True)
    if n in (1098,1102,1104,1105,1106,1107,1108,1109,1111,1113,1115,1118):
        save(R/f'check_{n}.jpg',np.vstack([ref,base,art]))
def generate(ids,commit):
    stack=Stack(D,1098,1118)
    atlas=np.full((4*816,4*1920),255,np.uint8)
    t=time.monotonic()
    hold=None
    for n,f in grab(ids,False):
        ref=f[FRAME]
        values=refine(n,ref)
        art,pig,coef,fracture,tint=values
        if n==1098:hold=values
        if n==1099 and hold is not None:
            _,pig,coef,fracture,tint=hold
        inspect_one(n,ref,art)
        if commit:
            if coef is not None:
                save(BRUSH/f'brush_{n}.png',coef)
                j,i=divmod(n-1098,4)
                atlas[j*816:(j+1)*816,i*1920:(i+1)*1920]=coef
            slate=save(PAINT/f'Slate_{n}.png',pig)
            stack.still(f'Slate_{n}',slate,200.,n,n)
            if fracture.max()>0:
                bright=np.empty((*fracture.shape,4),np.uint8)
                bright[:,:,:3]=(238,241,243)
                bright[:,:,3]=fracture
                x,y,w,h=c.boundingRect(fracture)
                bristles=save(PAINT/f'Ivory_{n}.png',bright[y:y+h,x:x+w])
                stack.still(f'Ivory_{n}',bristles,201.,n,n,x,y)
            # Small gauge extends one line past the aperture. Full-gate
            # transparency outside the picture is supplied by Studio.
            tex=save(PAINT/f'Falloff_{n}.png',tint)
            stack.still(f'Falloff_{n}',tex,202.,n,n,-5.5,-5.5,s=4.)
        print('seconds',round(time.monotonic()-t,1),'dry coverage',round(np.mean(fracture>0),4),flush=True)
    if commit:
        save(D/'wipe_atlas.png',atlas)
        stack.dump()
        print('Ready',len(stack.layers),flush=True)
if __name__=='__main__':
    args=[int(n) for n in sys.argv[1:]]
    generate(args or range(1098,1119),not args)
