"""Dark serif type, stippled plate tone and the burn-facing exposures."""
from serifs import *

def hues(name,n):
    ink=type_color(name)
    base=powder_color(name)
    if n==2958 and name=='all_her':ink=P([30,25,9])
    if n in (2870,2871,2872):
        index=n-2870
        ink=P([[88,93,119],[74,77,103],[57,65,86]][index])
        base=P([[154,168,202],[121,146,193],[148,159,180]][index])
    return ink,base
def paper_dust(alpha,name,n,x,y,s,noise):
    edge=29
    x0,y0=int(x)-edge,int(y)-edge
    w,h=field_of(name)
    w,h=int(w*s)+2*edge,int(h*s)+2*edge
    basis=P([[s*.5,0,x-x0],[0,s*.5,y-y0],[0.,0.,1.]])
    stroke=warp(u8(255.*alpha),basis,(w,h))
    d=c.distanceTransform(np.uint8(stroke<92),c.DIST_L2,5)
    d=blur(d,.62)
    peak=.68 if n<2958 or name=='verse' else .96
    width=17.6 if name=='verse' else 20.6 if n<2958 else 23.5
    exposure=unit((width-d)/width)
    fall=peak*smooth(exposure**1.05)
    powder=noise[y0:y0+h,x0:x0+w]
    # The cells are fixed in screen space as the baseline ascends.
    dots=smooth((fall-powder+.012)/.024)
    dots=blur(dots,.34)
    dots*=smooth(fall/.058)
    return dots,x0,y0
def emit(camera,name,alpha,curve,a,b,noise,front=False):
    tag=('burn_' if front else 'verse_')+name
    ink,paper=hues(name,a)
    keys=[]
    for n in range(a,b+1):
        x,y,s=curve[n]
        keys.append([n,x,132.+y,.5*s,1.,0.])
        if n in HOLDS:continue
        shade,x0,y0=paper_dust(alpha,name,n,x,y,s,noise)
        camera.unique('chalk_'+name,98,n,encode(hues(name,n)[1],shade),x0,y0+132)
        if front:camera.layers[-1]['front']=True
    camera.put(tag+'_'+str(a),100,encode(ink,alpha),keys,trim=False)
    if front:camera.layers[-1]['front']=True
def run():
    atlas=paths()
    cam=Board()
    noise=np.random.default_rng(129475).uniform(0.,1.,(816,1920)).astype(np.float32)
    for name,times in atlas.items():
        shape=P(read(MATS/('alpha_'+name+'.png')))/255.
        a,b=bounds(name)
        cuts=[(a,b,False)]
        if name in ('verse','hopeless'):
            cuts=[(2870,2870,True),(2871,2871,True),(2872,2872,True),(2873,2875,True),(2876,b,False)]
        if name=='all_her':cuts=[(2958,2958,False),(2959,b,False)]
        for start,end,front in cuts:
            emit(cam,name,shape,times,start,end,noise,front)
        print(name,len(times),flush=True)
    cam.marked('type')
if __name__=='__main__':run()
