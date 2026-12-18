"""Independent flame filigree. Settle the stencil on the local moving
outline, then expose only the pale dry-brush pigment within that support.
"""
import sys
from filigree import *
from march import caption
def base_atlas(i):
    ink=P(read(STUDY/f'lace_{i}_sharp.png'))/255.
    x,y=coords(*ink.shape)
    clip=((y>22.)|(x>321.)&(x<384.))&((y<901.)|(x>252.)&(x<336.)|(x>121.)&(x<198.))
    clip&=~((x>385.)&(y<751.))
    clip&=~((x>384.)&(y>898.))
    clip&=(x<449.)
    clip&=~((y<24.)&(x>368.))
    ink*=clip
    k,obj,boxes,_=c.connectedComponentsWithStats(np.uint8(blur(ink,2.)>.119))
    valid=np.array([0. if j==0 or row[-1]<89 else 1. for j,row in enumerate(boxes)],np.float32)
    live=blur(spread(valid[obj],3),1.8)
    ink*=live
    return unit((ink-.014)/.87)
def angle_compensation(stencil,target):
    h,w=stencil.shape
    def down(m):return c.resize(m,(w//2,h//2),interpolation=c.INTER_AREA)
    motion=align(down(target),down(stencil))
    offset=c.resize(motion,(w,h),interpolation=c.INTER_LINEAR)*2.
    stable=unit(blur(target,6.)/.15)
    offset*=stable[:,:,None]
    offset=blur(offset,3.7)*.89
    return lookup(stencil,offset)
def exposure(n,im,stencil,i):
    paper=region(im,i)
    under,quality=paint(paper)
    model=warp(stencil,mat(0,movement(n)-TOP),(WIDTH,816))
    calibrated=angle_compensation(model,under)
    if n>=3549:calibrated[340:]=.14*model[340:]+.86*calibrated[340:]
    # A thin brush follows the active edges. The pale page gives little
    # contrast, so locally carry more of the registered dry pattern.
    presence=smooth((blur(calibrated,3.25)-.016)/.123)
    outside=smooth((blur(calibrated,5.2)-.014)/.041)
    colour=P(paper[:,:,2])-P(paper[:,:,0])
    style=1.-smooth((colour-42.)/76.)
    confidence=unit((quality-.30)/.65)
    reliable=unit(.35*quality+.72*confidence)*style
    if n<3485:
        reliable[369:434]*=.33
        reliable[260:541]*=.85
    if n>=3485 and i:reliable[642:779,367:]=0.
    if i and n>=3531:reliable*=.57
    if n>=3549:reliable[334:]*=.41
    signal=unit(under*1.10)*outside*(.44+.56*presence)
    weighted=unit(.95*calibrated+.05*presence)
    alpha=weighted+reliable*(signal-weighted)
    alpha=unit(alpha+.078*blur(alpha,1.35))
    # Neither an edge crop nor an image from the source goes into this layer.
    alpha*=outside
    pigment=encode([244,247,251],alpha)
    if i: pigment=pigment[:,::-1].copy()
    return pigment
def make(shared=False):
    camera=Board()
    first,last=((3548,3587) if shared else (3436,3548))
    fields=[base_atlas(i) for i in (0,1)]
    for i,p in enumerate(fields):save(MATS/f'filigree_{i}.png',u8(p*255.))
    for n,im in grab(range(first,last+1),crop=False):
        if n in EXTRA_HOLDS:continue
        for i,side in enumerate(('l','r')):
            pic=exposure(n,im,fields[i],i)
            camera.hold(f'lace_{side}_{n}',91,pic,n,n+int(n+1 in EXTRA_HOLDS),width_x(i),132)
        if n%10==0:print('ornaments',n,flush=True)
    caption(camera,shared)
    camera.marked('shared' if shared else 'lace')
    print('tracks',first,last,len(camera.layers),flush=True)
if __name__=='__main__':make('--shared' in sys.argv)
