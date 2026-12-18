"""Quiet paint and sharp paint. Redistribute registered fine marks onto
the long painting, keeping high-frequency brush tracks in focus.
"""
from thermal import *
def inverse(frame,n,mesh):
    place=round(top(n))
    # Reconstruct in the inverse lens once to avoid erasing thin lines.
    screen=grid(WIDTH,HEIGHT)
    delta=zoom(mesh,PLATE)
    origin=screen+P([0.,place-top(n)])
    pull=origin-interpolate(delta,origin-delta)
    pic=c.remap(frame,pull,None,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
    mask=interpolate(unlettered(n,4),pull)
    return place,pic,mask
def focus(img):
    y=P(grey(img))
    d=y-blur(y,1.24)
    fine=shrink2(np.abs(d))
    return blur(fine,2.7)
def etch():
    drafts=read(MATS/'block.png')
    mesh=np.load(TRACK/'tremor.npz')
    chalk=np.zeros((*LAYOUT,3),np.float32)
    paper=np.zeros(LAYOUT,np.float32)
    tone=np.zeros(LAYOUT,np.float32)
    for i,(n,frame) in enumerate(shots(book())):
        place,pic,mask=inverse(frame,n,mesh[str(n)])
        roi=np.s_[place:place+HEIGHT]
        guide=drafts[roi]
        fm=focus(pic)
        g=focus(guide)
        focus_score=np.clip(((.97+fm)/(.97+g))**2.16,.053,14.)
        # Reject flare and deep shadow differences without pulling
        # crisp edges towards the coarse preliminary registration.
        diff=blur(P(shrink2(grey(pic)))-P(shrink2(grey(guide))),2.9)
        gain=1./(1.+np.abs(diff/18.)**2)
        weight=unit(mask)*envelope(n,1.36)
        w=weight*zoom(focus_score*gain,PLATE)
        w=np.maximum(.001*weight,w)
        chalk[roi]+=P(pic)*w[:,:,None]
        paper[roi]+=w
        tone[roi]+=weight
        if i%9==0:
            print(n,'focus',np.percentile(focus_score,[25,50,75,99]).round(2),flush=True)
    result=chalk/np.maximum(.0001,paper[:,:,None])
    hidden=paper<.0001
    result[hidden]=drafts[hidden]
    result=pad(u8(result))
    save(MATS/'first.png',result)
    save(STUDY/'support.jpg',u8(np.minimum(255.,20.*paper)))
def varnish():
    base=read(MATS/'first.png')
    # A restrained deconvolution compensates for residual shimmer in
    # the registration. Do not add artificial dots in paper or shadow.
    y=P(grey(base))
    fine=y-blur(y,1.08)
    medium=y-blur(y,2.5)
    grade=smooth((blur(np.abs(medium),1.17)-.4)/3.)
    edge_factor=unit(1.24-.019*abs(medium))
    blend=np.clip((.61*fine+.175*medium)*grade*edge_factor,-8.,8.)
    result=u8(P(base)+blend[:,:,None])
    save(MATS/'painting.png',result)
    print('finished',result.shape,flush=True)
if __name__=='__main__':
    etch()
    varnish()
