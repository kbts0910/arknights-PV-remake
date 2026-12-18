"""Hand-correct uncovered margins, remove isolated stencil residue
and share clean character artwork between the sword, mask and child poses.
"""
from mend import *
def merge(pic,extra,weight):
    return c.blendLinear(extra,pic,P(weight),P(1.-weight))
def patch(pic,extra,weight,x=0,y=0):
    h,w=weight.shape
    view=pic[y:y+h,x:x+w]
    view[:]=merge(view,extra[y:y+h,x:x+w],weight)
def top_and_road(pic):
    original=registered(0)
    permit=P(coverage(0)>0)
    h,w=pic.shape[:2]
    # Original material is sharpest across the shadows on the belt.
    # Fade into the other pose only within the moving glyph's voids.
    skin=permit[:261].copy()
    fuse=smooth((blur(skin,6.8)-.41)/.55)*skin
    limit=smooth((np.arange(261,dtype=P)[:,None]-156.)/50.)
    patch(pic,original,fuse*(1.-limit))
    # The very bottom is visible for less than two exposures.
    # Tint the foot locally. The right boot belongs to the second guard.
    off=1230
    x,y=coords(h-off,w)
    original_low=original[off:]
    joined=pic[off:]
    observed=permit[off:]
    fringe=smooth((x-748.)/125.)*smooth((1907.-x)/96.)
    pull=smooth((y-84.)/94.)*fringe
    dark=unit((P(joined[:,:,1])-P(original_low[:,:,1])-11.)/23.)
    pull=np.maximum(pull,spread(dark*fringe,4))
    take=smooth((blur(observed,3.5)-.48)/.5)*observed*(1.-pull)
    edge=unit((y-90.)/116.)
    tint=smooth((x-912.)/155.)*smooth((1244.-x)/101.)*edge
    joined[:]=u8(P(joined)*(1.-.205*tint[:,:,None]))
    pic[off:]=merge(joined,original_low,take)
def repair_banner(pic):
    pic[:,2058:]=pic[:,2057:2058]
    # Remove a hint of a far diagonal ornament beyond the right boot.
    edge=pic[317:478,2009:2058]
    paper=c.resize(pic[321:470,1987:2008],(49,161),interpolation=c.INTER_CUBIC)
    t=smooth((np.arange(49,dtype=P)[None,:]-4.)/24.)
    edge[:]=merge(edge,paper,np.ones(edge.shape[:2],np.float32)*t)
def sword_backlight(pic):
    master=canvas(0)
    M=mat(-.75,-1.4)@world(2)@np.linalg.inv(world(0))
    w,h=1176,SIZES[2][1]
    other=warp(master,M,(w,h),c.BORDER_REPLICATE,c.INTER_CUBIC)
    x,y=coords(h,w)
    # Recover the dark helmet from the advance shot, then let the
    # horizontal sunlight wash move past it on a separate light track.
    take=smooth((y-140.)/46.)*smooth((803.-x)/202.)
    take=np.maximum(take,smooth((y-792.)/134.)*smooth((1113.-x)/116.))
    patch(pic,blur(other,.76),take)
    pic[:36,:]=pic[36:37,:]
    pic[:,2479:]=pic[:,2478:2479]
    paper=pic[:,2264:2479]
    # Do not let a late caption remain in the exposed paper to the right.
    clean=blur(paper,8.)
    fade=smooth((np.arange(215,dtype=P)[None,:]-84.)/74.)
    paper[:]=merge(paper,clean,np.ones(paper.shape[:2],np.float32)*fade)
def visor_backlight(pic):
    M=mat(1.29,-.2)@world(3)@np.linalg.inv(world(4))
    H=canvas(4)
    h,w=SIZES[3][1],575
    cand=warp(H,M,(w,h),c.BORDER_REPLICATE,c.INTER_CUBIC)
    x,y=coords(h,w)
    take=smooth((420.-x)/208.)*smooth((y-510.)/125.)
    patch(pic,cand,take)
    # Gradual off-axis falloff at the upper gate.
    pic[:77]=pic[77:78]
    pic[953:]=pic[952:953]
def close_face(pic):
    M=mat(.2,-.3)@world(4)@np.linalg.inv(world(1))
    other=warp(canvas(1),M,SIZES[4],c.BORDER_REPLICATE,c.INTER_CUBIC)
    x0=1656
    h,w=pic[:,x0:].shape[:2]
    x,y=coords(h,w)
    x+=x0
    # The original terminal flash hides the right eye and forehead.
    # Share the unoccluded face, cloak and sleeve from the medium shot.
    use=smooth((x-1800.)/204.)*smooth((y-137.)/145.)
    use=np.maximum(use,smooth((x-1570.)/223.)*smooth((y-867.)/125.))
    patch(pic,other,use,x0,0)
    floor=868
    conceal=pic[floor:,1196:1668]
    replacement=other[floor:,1196:1668]
    x,y=coords(*conceal.shape[:2])
    alpha=smooth((x-229.)/132.)*smooth((y-32.)/82.)
    conceal[:]=merge(conceal,replacement,alpha)
    # Fully opaque warm paper at the left margin.
    left=pic[:,:595]
    clean=blur(c.resize(left,(50,99),interpolation=c.INTER_AREA),1.4)
    clean=c.resize(clean,(595,pic.shape[0]),interpolation=c.INTER_CUBIC)
    alpha=unit((578.-np.arange(595,dtype=P)[None,:])/99.)
    left[:]=merge(left,clean,np.ones(left.shape[:2],np.float32)*alpha)
def sharpen(pic,i):
    edge=P(pic)-P(blur(pic,1.24 if i in (2,3) else 1.04))
    edge=np.clip(edge,-16.,16.)
    return u8(P(pic)+edge*(.40,.46,.47,.5,.49)[i])
def finish(groups):
    corrections=(top_and_road,repair_banner,sword_backlight,visor_backlight,close_face)
    for i in groups:
        pic=read(texture(i,'join'))
        corrections[i](pic)
        save(texture(i,'canvas'),sharpen(pic,i))
        print(SEQUENCE[i],flush=True)
if __name__=='__main__':finish(list(map(int,sys.argv[1:])) or (0,1,2,4,3))
