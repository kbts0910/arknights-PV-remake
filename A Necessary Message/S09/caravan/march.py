"""Two-line travelling caption across the turn.
MARCHES ON AND ON / WITH THE WILL TO SURVIVE.
The baseline is anchored in the projected frame, independent of the camera.
"""
from filigree import EXTRA_HOLDS
import warnings
from painter import *
ORIGIN=(1240,675)
SIZE=(232,71)
ROWS=(0,36,71)
def strip(pic,k=0):
    x,y=ORIGIN;w,h=SIZE
    return pic[y:y+h,x-k:x+w]
def sign(clip,positive):
    g=P(clip[:,:,1])
    k=c.getStructuringElement(c.MORPH_ELLIPSE,(7,7))
    if positive:
        base=c.morphologyEx(g,c.MORPH_OPEN,k)
        a=unit((g-base)/np.maximum(43.,173.-base))
    else:
        base=c.morphologyEx(g,c.MORPH_CLOSE,k)
        a=unit((base-g)/np.maximum(36.,base-145.))
    return a
def back():
    signals=[]
    instant=[3549,3554,3559,3564,3569,3574,3579,3584,3586]
    for n,f in grab(instant,crop=False):
        pic=strip(f[132:948])
        l=sign(pic,False)
        valid=pic.min(2)>133
        signals.append(np.where(valid,l,np.nan))
    # The red inscription slides across individual letters.
    # Register the dark ink only where the paper shines through.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        result=np.nanmedian(np.stack(signals),axis=0)
    return unit(np.nan_to_num(result)*1.08)
def where(paper,ink):
    bright=sign(paper,True)
    shadow=sign(paper,False)
    combined=unit((bright+shadow)*.9)
    all_scores=[]
    for signal in [bright,shadow,combined]:
        measure=c.matchTemplate(signal,ink,c.TM_CCOEFF_NORMED)[0]
        i=int(np.argmax(measure))
        d=0.
        if 0<i<len(measure)-1:
            l,m,r=measure[i-1:i+2]
            d=np.clip(.5*(l-r)/min(-.0001,l+r-2.*m),-.5,.5)
        all_scores.append((float(measure[i]),i+d))
    return max(all_scores)
def measure():
    ink=back()
    save(MATS/'march_shadow.png',u8(255.*ink))
    fit=[]
    for n,f in grab(range(3485,3588),crop=False):
        pic=strip(f[132:948],167)
        q,x=where(pic,ink)
        fit.append([n,x+ORIGIN[0]-167,q])
    np.savetxt(TRACK/'march.csv',fit,fmt='%.5f',delimiter=',')
def positions():
    return {int(n):float(x) for n,x,q in np.loadtxt(TRACK/'march.csv',delimiter=',')}
def letters():
    p=positions()
    a=P(read(MATS/'march_shadow.png'))/255.
    stamps=[]
    for n,f in grab([3485,3515,3518,3544,3548],crop=False):
        x,y=p[n],ORIGIN[1]
        pic=warp(f[132:948],mat(-x,-y),SIZE,interp=c.INTER_CUBIC)
        stamps.append(sign(pic,True))
    b=np.median(np.stack(stamps),axis=0)
    # The light and dark exposures each reach strokes obscured in the other.
    mix=unit(np.maximum(.55*b+.65*a,1.12*b))
    x,y=coords(*mix.shape)
    mix*=(y>4.)&(y<65.)&(x>8.)&(x<224.)
    mask=unit((mix-.035)/.90)
    return mask
def caption(camera,shared=False):
    ink=letters()
    p=positions()
    for side,(a,b) in enumerate(zip(ROWS,ROWS[1:])):
        slab=ink[a:b]
        for idx,(low,high) in enumerate([(3548,3548),(3549,3587)] if shared else [(3485,3548)]):
            colour=P([135.,149.,165.] if idx else [147.,166.,194.])
            if idx:colour=P([142.,151.,166.])
            tag='march_'+str(side)+('_paper' if idx else '_road')
            x,y=ORIGIN
            keys=[]
            for n in range(low,high+1):
                center=x if n>=3540 else p[n]
                keys.append([n,center,132.+y+a,1.,1.,0.])
            if low>=3549:keys=[keys[0],keys[-1]]
            camera.put(tag+'_mist',137,encode([202,225,247],blur(slab,1.95)*.29),keys)
            camera.put(tag,138,encode(colour,slab),keys)
    save(STUDY/'march_check.png',u8(ink*255.))
if __name__=='__main__':measure()
