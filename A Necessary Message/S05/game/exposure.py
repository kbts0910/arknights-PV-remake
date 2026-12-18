"""Recover selective exposure and geometric correspondences in the
artwork. All coordinates are in the 1920×816 interior of the optical gate.
"""
from board import *
from Studio.layers import draw,textures
from trace import white_mask
import bisect
WORK=BASE/'study'/'calibration'
WORK.mkdir(exist_ok=True,parents=True)
MATS=BASE/'materials'
MATS.mkdir(exist_ok=True)
CAM=BASE/'camera'
P=np.float32
X0,W,H=0,1920,816
FRAME=(1920,816)
def screen():
    return Scene(['S05/game/'+q+'.json' for q in ('letterpress','caption','border','ribbon')],origin=132,h=816)
def cover(scene,n):
    # Reconstruct coverage using only the authored title and ornament
    # geometry; reject the residual fine whites on the marble separately.
    out=np.zeros((816,1920,3),np.uint8)
    for obj,pose in scene.byframe[n]:
        image=textures.get(obj['file']).copy()
        image[:,:,:3]=255
        draw(out,image,pose,132)
    return out[:,:,0]
def white_only(scene,n):
    return scene.render(n)
def alpha(art,n,native):
    coverage=cover(art,n)
    bright=white_mask(native)
    mask=(coverage>=23)|bright
    # Dusted border grains and their chroma fringes must not follow
    # camera motion with the floor once the type has been removed.
    if n<2016:
        for sub in [np.s_[:,:298],np.s_[:,-298:]]:
            p=native[sub].astype(np.float32)
            gain=p[:,:,1]-shrink(blur(p[:,:,1],.75),9)
            near=spread((coverage[sub]>6).astype(np.uint8),11)
            mask[sub]|=(gain>25.)&(near>0)
    elif n<2077:
        guard=coverage[:352]>5
        mask[:352]|=guard
    a=spread(mask.astype(np.uint8),3)
    a=np.maximum(a,spread((coverage>11).astype(np.uint8),2))
    return a.astype('float32')
def diffuse(rgb,known):
    # Harmonic extension by normalized convolution. Carry colour along
    # the sides of the letters so a dark diagonal does not turn white.
    weight=np.maximum(.0,np.float32(known))
    layers=[]
    accum=rgb.astype(np.float32)*weight[:,:,None]
    while weight.shape[1]>=18 and weight.shape[0]>=15:
        layers.append((accum,weight))
        accum=c.pyrDown(accum)
        weight=c.pyrDown(weight)
    value=accum/np.maximum(.008,weight[:,:,None])
    if weight.max()<=.01:value[:]=[16.,15.,14.]
    for a,w in layers[::-1]:
        up=c.pyrUp(value,dstsize=(w.shape[1],w.shape[0]))
        colour=a/np.maximum(.0001,w[:,:,None])
        gain=unit(w*5.)
        value=up+(colour-up)*gain[:,:,None]
    return value
def fill(img,mask):
    if np.max(mask)<.5:return img.copy()
    known=1.-mask
    broad=diffuse(img,known)
    low=c.resize(img,(640,272),interpolation=c.INTER_AREA)
    low_mask=spread(c.resize(mask,(640,272),interpolation=c.INTER_AREA),1)
    method=c.inpaint(low,np.uint8(low_mask>.02),2.4,c.INPAINT_TELEA)
    edge=c.resize(method,FRAME,interpolation=c.INTER_CUBIC)
    blend=.65*edge+.35*broad
    return u8(img*known[:,:,None]+blend*mask[:,:,None])
def coords(h=816,w=1920):
    y,x=np.indices((h,w),np.float32)
    return x,y
def compose(m):
    h=np.eye(3)
    for a in m:h=a@h
    return h/h[2,2]
@lru_cache(2)
def projections():
    return np.load(CAM/'projection.npy')
def move(start,end,kind=0):
    q=projections()
    if start==end:return np.eye(3)
    if start>end:return np.linalg.inv(move(end,start,kind))
    return compose(q[start+1-START:end+1-START,kind])
def mapping(v,xy):
    xy=P(xy)
    return c.perspectiveTransform(xy.reshape(-1,1,2),v).reshape(xy.shape)
def mat(dx=0.,dy=0.):
    return np.float64([[1.,0.,dx],[0.,1.,dy],[0.,0.,1.]])
def camera(frame,H,size=FRAME,border=c.BORDER_CONSTANT,mode=c.INTER_LINEAR):
    return c.warpPerspective(frame,H,size,flags=mode,borderMode=border)
def window(keys,n):
    i=bisect.bisect_right(keys,n)
    if not i:return keys[0],keys[0],0.
    if i>=len(keys):return keys[-1],keys[-1],0.
    a,b=keys[i-1],keys[i]
    if a==n:return a,a,0.
    return a,b,float((n-a)/(b-a))
def guide_frames(what):
    requests=list(what)
    scene=screen()
    for n,f in grab(requests,crop=False):
        r=f[132:948]
        mask=alpha(scene,n,r)
        yield n,r,mask
def study(names):
    for n,img,mask in guide_frames(names):
        clean=fill(img,mask)
        save(WORK/f'loose_{n}.jpg',clean)
        print('study',n,round(100.*float(mask.mean()),2),flush=True)
if __name__=='__main__':
    study([1898,1900,1904,1908,1912,1916,1921,1926,1931,1936,1941,1946,1950,1953,
           1955,1957,1959,1961,1962,1965,1970,1976,1977,1980,1986,1994,1995,1997,
           2000,2005,2010,2013,2014,2016,2020,2030,2050,2070,2077,2090,2101,2103,
           2105,2109,2111,2113,2115,2117,2120,2126,2136,2140,2143,2145])
