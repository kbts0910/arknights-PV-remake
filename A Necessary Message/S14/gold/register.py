"""Gilded print key. Estimate the heating distortion and stationary letterpress
from several exposures of the same parchment. No film images retained."""
from typeset import *
LOW=(160,46)
TEXT=np.s_[193:366,286:1654]
WIDTHS=np.s_[193:366,286:1654]
def rim(img,n):
    # The repeated gate is dark grey. The soft rim changes with the
    # incoming wash of light, especially at the very beginning.
    return [c.resize(p,(120,32),interpolation=c.INTER_AREA) for p in (img[132:TOP],img[BOTTOM:948])]
def colour(n):
    return P([62.,91.,227.] if red(n) else [246.,248.,251.])
def subsample(d,size):
    return c.resize(d,size,interpolation=c.INTER_AREA)
def smooth_map(z,w,size=LOW,sigma=.83):
    w=P(w)
    m=blur(subsample(w,size),sigma)
    v=blur(subsample(z*w[:,:,None],size),sigma)
    return v/np.maximum(.0001,m[:,:,None])
def backdrop(src,pan,n):
    # Remove the broad change in photographic exposure in the letter line
    # using a robust field. Work in 24-by-24-pixel cells.
    q=P(src[TEXT]);a=P(pan[TEXT])
    d=q-a
    init=smooth_map(d,np.ones(d.shape[:2],np.float32),(56,8),.65)
    shape=(d.shape[1],d.shape[0])
    d0=zoom(init,shape)
    w=1./(1.+np.max(np.abs(d-d0),axis=2)**2/150.)
    adj=smooth_map(d,w,(78,11),.58)
    return np.clip(a+zoom(adj,shape),0.,249.)
def key(bg,src,n):
    q=P(src[TEXT])
    w=(colour(n)-bg)
    e=((w*w).sum(2))
    # Prefer stamps set on dark ground when combining white exposures.
    v=((q-bg)*w).sum(2)/np.maximum(56.,e)
    ok=(e/(1320.+e))**2
    return unit(v),ok
def weighted(arr,w):
    # Weighted median with a slight bias towards the sharper date. Transmission
    # fluctuates at the edge as different islands of the fog cover it.
    ids=np.argsort(arr,axis=0)
    a=np.take_along_axis(arr,ids,0)
    wt=np.take_along_axis(w,ids,0)
    cnt=np.cumsum(wt,axis=0)
    idx=np.argmax(cnt>cnt[-1:]*.55,axis=0)
    return np.take_along_axis(a,idx[None,...],0)[0]
def clean(n,a):
    support=1.-unlettered(n)[TEXT]
    t=unit((a-.10)/.84)*support
    # Keep hairlines and detached serifs. Remove small isolated grains
    # from the long strokes of the painting.
    num,lab,stats,ctr=c.connectedComponentsWithStats(np.uint8(t>.10),8)
    keep=stats[:,4]>6
    keep[0]=False
    m=spread(np.float32(keep[lab]),2)
    b=t*m
    b*=.98+.02*unit(b*1.4)
    return b
def adjoin():
    outlines={}
    for label,(i,j) in RANGES.items():
        arrays=np.load(TRACK/(label+'_type.npz'))
        a=weighted(arrays['v'].astype('float32')/255.,arrays['weights'].astype('float32')/255.)
        mat=clean(i,a)
        name=label.upper()
        save(MATS/(name+'.png'),u8(mat*255.))
        save(STUDY/(name+'_raw.jpg'),np.vstack([u8(a*255.),u8(mat*255.)]))
        print(name,'visible stroke area',round(float(mat.sum()),1),flush=True)
        outlines[name]=mat
    save(STUDY/'letters.jpg',u8(np.vstack(list(outlines.values()))*255.))
def press():
    panel=read(MATS/'painting.png')
    mesh=np.load(TRACK/'tremor.npz')
    stacks={}
    ns=[*distinct(5120,5157)[::2],*distinct(5158,5206)[::2],*distinct(5207,5296)[::3]]
    for k,(n,f) in enumerate(shots(ns)):
        label=title(n)
        rows=stacks.setdefault(label,[])
        v=view(panel,n)
        if str(n) in mesh.files:m=mesh[str(n)]
        else:m=heat(n,v,f)
        a=bend(v,m)
        bg=backdrop(f,a,n)
        t,w=key(bg,f,n)
        rows.append([u8(t*255.),u8(w*255.)])
        if k%9==0:print(n,t.mean().round(4),flush=True)
    for k,r in stacks.items():
        np.savez_compressed(TRACK/(k+'_type.npz'),v=np.stack([v for v,w in r]),weights=np.stack([w for v,w in r]))
    adjoin()
if __name__=='__main__':
    if 'adjoin' in sys.argv:adjoin()
    else:press()
