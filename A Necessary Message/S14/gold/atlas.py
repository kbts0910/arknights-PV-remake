"""Construct a registration painting from overlapping exposures."""
from measure import *
ADVANCE=4.45
MARGIN=16
WORLD=(1920,1368)
LAYOUT=(WORLD[1],WORLD[0])
FALL=175
def top(n):return MARGIN+ADVANCE*(FALL-tick(min(n,5294)))
def at(n,x=0.,y=0.):
    return [n,x,TOP-top(n)+y,1.,1.,0.]
def lifts(a=START,b=END):
    return [[n,tick(n),top(n),TOP-top(n)] for n in range(a,b+1)]
def title(n):
    if n<5158:return 'hold'
    if n<5207:return 'peace'
    return 'sing'
def red(n):return n in (5158,5159,5207,5208)
RANGES={'hold':(5114,5157),'peace':(5158,5206),'sing':(5207,5296)}
PAPER={'hold':[(292,237,640,315),(628,193,1268,360),(1259,240,1648,313)],
       'peace':[(292,237,640,315),(689,191,1199,365),(1238,240,1648,313)],
       'sing':[(324,237,660,315),(664,187,1255,365),(1244,240,1597,313)]}
def unlettered(n,margin=0):
    mask=np.ones((HEIGHT,WIDTH),np.float32)
    for l,u,r,b in PAPER[title(n)]:mask[u-margin:b+margin,l-margin:r+margin]=0.
    return mask
def book():
    return [*range(START,5129,2),*distinct(5130,5269)[::4],*distinct(5270,5287)[::3],5290,5292,5294,5295,5296]
def view(im,n,linear=False,border=c.BORDER_REPLICATE):
    a=top(n)
    r=int(a)
    m=np.float64([[1.,0.,0.],[0.,1.,r-a]])
    return c.warpAffine(im[r:r+HEIGHT+2],m,PLATE,flags=c.INTER_LINEAR if linear else c.INTER_CUBIC,borderMode=border)
def restore(im,n):
    x=top(n)
    s=round(x)
    data=c.warpAffine(im,np.float64([[1.,0.,0.],[0.,1.,x-s]]),PLATE,flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    return s,data
def envelope(n,soft=1.):
    v=np.arange(HEIGHT,dtype=np.float32)
    first=top(n)
    z=v+first
    high=smooth((v+3.)/(45.*soft))
    low=smooth((HEIGHT+3.-v)/(47.*soft))
    # Preserve the final few pixels at each extremity. The first
    # 11 exposures are sunstruck and need a controlled hand-off.
    high+=smooth((83.-z)/44.)*(1.-high)
    low+=smooth((z-1280.)/53.)*(1.-low)
    lit=smooth((n-5114.)/12.)
    bright=smooth((z-1244.)/66.)
    priority=(1.-bright)*(.033+.967*lit)+bright
    return np.maximum(.002,high*low*priority)[:,None]
def staging():
    ink=np.zeros((*LAYOUT,3),np.float32)
    weight=np.zeros(LAYOUT,np.float32)
    for n,frame in shots(book()):
        mask=unlettered(n)
        w=mask*envelope(n)
        s,G=restore(frame,n)
        _,a=restore(w,n)
        ink[s:s+HEIGHT]+=P(G)*a[:,:,None]
        weight[s:s+HEIGHT]+=a
    guide=u8(ink/np.maximum(.0001,weight[:,:,None]))
    pad(guide)
    print('visible',int((weight[17:1349]<.00001).sum()),float(weight.max()),flush=True)
    save(MATS/'block.png',guide)
def pad(guide):
    lo=round(top(END))
    hi=round(top(START))+HEIGHT
    guide[:lo]=guide[lo]
    guide[hi:]=guide[hi-1]
    return guide
def compile_camera():
    assert tick(END)==FALL
    survey=np.loadtxt(TRACK/'survey.csv',delimiter=',',skiprows=1)
    assert tuple(int(n) for n in survey[1:-1][survey[1:-1,2]<.5,0])==HOLDS
    np.savetxt(TRACK/'pan.csv',lifts(),delimiter=',',fmt=['%d','%d','%.4f','%.4f'],
              header='frame,exposure,painting_top,full_screen_offset_y',comments='')
if __name__=='__main__':
    compile_camera()
    staging()
