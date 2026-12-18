"""Cross-pose paint repair and dry-edge continuation."""
from rail import *
from camera_rig import pairs,robust
def registered(i):return read(texture(i,'registered'))
def coverage(i):return read(texture(i,'count'))
def shape(i):return SIZES[i][::-1]
def context(i,ref):
    pic=registered(i)
    use=coverage(i)>0
    if i==0:
        # Cut right across unsupported letters over the bottom of the walk.
        use[1321:,846:1844]=False
        use[:155,1140:1820]=False
    return pic,use
def align(drawing,sample,known):
    def soft(pic):return blur(c.cvtColor(pic,c.COLOR_BGR2GRAY),1.9)
    seed=(known.astype(np.uint8)*255)
    stable=shrink(seed,18)
    x,y=pairs(soft(sample),soft(drawing),stable)
    H,cnt,err=robust(x,y,False,4.1)
    if cnt<14 or np.linalg.norm(H[:2,2])>12.:H=np.eye(3)
    return H,cnt,err
def donor(i,j,ref=None):
    if j==-1:return ref,np.ones(ref.shape[:2],np.uint8),world(i)
    orig,area=context(j,ref)
    return orig,np.uint8(area),world(i)@np.linalg.inv(world(j))
def transplant(i,pic,known,j,ref):
    size=SIZES[i]
    src,valid,M=donor(i,j,ref)
    prior=warp(src,M,size)
    sample_ok=warp(valid*255,M,size)>253
    overlap=known&sample_ok
    if overlap.sum()<2200:return pic,known
    H,cnt,err=align(pic,prior,overlap)
    M=H@M
    prior=warp(src,M,size,interp=c.INTER_CUBIC)
    sample_ok=warp(valid*255,M,size)>253
    missing=~known&sample_ok
    if not np.any(missing):return pic,known
    print(SEQUENCE[i],'from',SEQUENCE[j] if j>=0 else 'broad',int(missing.sum()),np.round(H[:2,2],2).tolist(),cnt,round(err,2),flush=True)
    contact=sample_ok&known
    # Blend only a local colour correction, never the visible content.
    w,h=size
    tiny=(w//12,h//12)
    down=lambda x: c.resize(x,tiny,interpolation=c.INTER_AREA)
    residual=down((P(pic)-P(prior))*contact[:,:,None])
    r=down(P(contact))
    tint=carry(residual/np.maximum(.001,r[:,:,None]),unit(r*1.8))
    tint=c.resize(blur(tint,1.35),(w,h),interpolation=c.INTER_CUBIC)
    correction=np.clip(tint[missing],-33.,33.)
    pic[missing]=u8(P(prior[missing])+correction)
    known[missing]=True
    return pic,known
def fill(pic,known):
    if np.all(known):return pic
    full=carry(pic,known)
    pic[~known]=u8(full[~known])
    return pic
def plan(i,ref):
    pic,known=context(i,ref)
    if i==0:
        # The first camera looks beyond the broad reference at the top.
        # Use the guard from the third camera and feet from the second.
        donors=[2,1,3,-1]
    elif i==1:donors=[4,0,2,-1]
    elif i==2:donors=[0,3,1]
    elif i==3:donors=[0,2,4,1,-1]
    else:donors=[1,-1]
    for j in donors:pic,known=transplant(i,pic,known,j,ref)
    pic=fill(pic,known)
    return pic
def mend(groups):
    ref=frames([REF])[REF][132:948].copy()
    for i in groups:
        pic=plan(i,ref)
        save(texture(i,'join'),pic)
        print(i,SEQUENCE[i],flush=True)
if __name__=='__main__':mend(list(map(int,sys.argv[1:])) or range(5))
