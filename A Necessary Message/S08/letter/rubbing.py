"""White rubbing above the serif line.
This effect has an evolving, granular outline. Separate the chalk pigments
into monochrome holdouts inside the footprint of each word. No scenery RGB
is carried by these masks. All and Her can be displaced independently.
"""
from painter import *
from rig import *
from Studio.layers import draw,textures
TOP=(0,0,726,272)
BASELINE=(0,377,913,816)
def strokes(x,y,h,n):
    if h==0:
        bound=nmap(n,{2960:261,2962:258,2975:251,3000:233,3035:225,3061:198})
        edge=smooth((bound-y)/23.)
        left=x<306
        right=(x>=315)
        # Keep the lamp aperture out of the rubbing at the trough
        # between the last L and the crossbar of the H.
        glow=((x>250)&(x<354)&(y>168))
        return edge*smooth((714.-x)/22.)*(~glow)*(left|right)
    start=nmap(n,{2972:415,3000:399,3040:369,3061:366})
    ylimit=nmap(n,{2972:815,2974:816,3000:812,3035:794,3061:780})
    g=smooth((y-start)/28.)*smooth((904.-x)/23.)
    if n>2975:g*=smooth((ylimit+25.-y)/35.)
    # Avoid snow patches, lantern base and white edge of the foreground page.
    g*=~((x<164.)&(y<447.))
    g*=~((x>734.)&(y<478.))
    g*=~((x>500.)&(x<663.)&(y>782.))
    return g
def base(n,field,words):
    # Estimate the white remaining above snow and print without exposing
    # the same bright streak twice.
    panel=screen(n,field)
    for obj,pose in words.byframe[n]:
        draw(panel,textures.get(obj['file']),pose,132)
    return panel
def extract(f,under,rect,name,n):
    x0,y0,x1,y1=rect
    source=P(f[y0:y1,x0:x1])
    paper=P(under[y0:y1,x0:x1])
    y,x=np.indices(source.shape[:2],np.float32)
    x+=x0;y+=y0
    gate=strokes(x,y,name,n)
    neutral=source.min(2)
    purity=source.max(2)-neutral
    delta=source-paper
    # The letter is warmer than the oil paint and brighter in each channel.
    # Use all channels when the local paint is already close to white.
    pigment=P([242.,242.,245.])
    distance=pigment[None,None]-paper
    alpha=unit(np.sum(distance*delta,axis=2)/np.maximum(317.,np.sum(distance*distance,axis=2)))
    score=smooth((neutral-91.)/105.)*smooth((92.-purity)/53.)
    strong=smooth((neutral-204.)/32.)*smooth((32.-purity)/20.)
    # In bright areas, retain the white residual only in a neighbourhood of a serif.
    light=smooth((paper.min(2)-179.)/46.)
    change=smooth((delta.max(2)-7.)/27.)
    dark=smooth((delta.min(2)-5.)/38.)
    alpha=unit(alpha*1.13)*score*dark
    tight=(x>698.)&((abs(x-723.)<22.)|(abs(x-803.)<23.)|(abs(x-864.)<23.))
    alpha=np.maximum(alpha,strong*change*light*tight)
    if name==0:
        lamp=(x>231.)&(x<376.)&(y>75.)
        alpha[lamp]*=smooth((delta.max(2)[lamp]-10.)/40.)
    # Reject blurred passing beams: the powdered edge has high local variation.
    grain=abs(neutral-blur(neutral,1.1))
    local=blur(grain,3.8)
    detail=smooth((local-1.45)/5.6)
    alpha*=np.maximum(.25+.75*detail,smooth((neutral-207.)/27.))
    alpha*=gate
    if name==1:
        # Isolated flecks are part of the dry-brush signature.
        alpha=unit(alpha+.28*blur(alpha,1.3)*smooth((neutral-123.)/46.))
    alpha[alpha<.028]=0.
    return alpha
def run():
    panel=read(MATS/'paint_1.png')
    typeface=show(['sweeps','flecks','type'])
    cam=Board()
    for n,f in grab(range(2960,3062),crop=False):
        if n in HOLDS:continue
        img=f[132:948]
        nominal=base(n,panel,typeface)
        a=extract(img,nominal,TOP,0,n)
        cam.unique('dust_all',103,n,encode([242,242,245],a[:,:310]),0,132)
        cam.unique('dust_her',103,n,encode([242,242,245],a[:,310:]),310,132)
        if n>=2972:
            b=extract(img,nominal,BASELINE,1,n)
            cam.unique('dust_strength',103,n,encode([242,242,245],b),0,132+BASELINE[1])
        if n%12==0:print('rubbing',n,flush=True)
    cam.marked('rubbing')
if __name__=='__main__':run()
