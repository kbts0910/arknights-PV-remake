"""Common drawing and exposure utilities for the full-frame scenic rig. Straight alpha, BGR."""
from pathlib import Path
import sys,json
from functools import lru_cache
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from Studio.source import save,read,np,c,unit,grab,u8
from Studio.layers import Stack,Scene

c.setNumThreads(2)
ART=BASE/'art'
ART.mkdir(exist_ok=True)
START,END=5114,5296
HOLDS=(5127,5152,5176,5201,5225,5250,5274)


def surface_at(n):
    return n-1 if n in HOLDS else n
def end_at(n):
    return n+1 if n+1 in HOLDS else n
def hermite(data,n):
    times=sorted(data)
    i=np.clip(int(np.searchsorted(times,n))-1,0,len(times)-2)
    a,b,d,e=[np.asarray(data[times[j]],np.float32) for j in (max(0,i-1),i,i+1,min(len(times)-1,i+2))]
    t=float(np.clip((n-times[i])/(times[i+1]-times[i]),0.,1.))
    return (2*b+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t)*.5
def field(seed,shape,xcell=1,ycell=None):
    h,w=shape
    rnd=np.random.default_rng(seed)
    sample=rnd.standard_normal((max(2,h//(ycell or xcell)),max(2,w//xcell)),dtype='float32')
    return c.resize(sample,(w,h),interpolation=c.INTER_CUBIC)
def smooth(a):
    a=unit(a)
    return a*a*(3.-2.*a)
def blur(p,s):
    if s<=.05:return p.copy()
    return c.GaussianBlur(p,(0,0),s)
def encode(col,alpha):
    h,w=alpha.shape
    dst=np.empty((h,w,4),np.uint8)
    dst[:,:,:3]=u8(col)
    dst[:,:,3]=u8(255.*unit(alpha))
    dst[dst[:,:,3]==0]=0
    return dst
def premul(dst):
    d=dst.astype(np.float32)
    d[:,:,:3]*=d[:,:,3:]/255.
    return d
def straight(d):
    d[:,:,:3]*=255./np.maximum(.01,d[:,:,3:])
    d[d[:,:,3]<=.5]=0
    return u8(d)
def shade_fade(pic,s):
    return straight(blur(premul(pic),s)) if s else pic
def poly(shape,pts):
    f=np.zeros(shape,np.uint8)
    c.fillPoly(f,[np.int32(np.rint(pts))],255,lineType=c.LINE_AA)
    return f.astype(np.float32)/255.
def box(n,last,x=0,y=0,a=1.,s=1.,r=0.):
    return [[j,x,y,s,a,r] for j in sorted({n,last})]
def around(data,a,b):
    return {k:v for k,v in data.items() if a<=k<=b}
def indexed(arr,n):
    return arr[min(len(arr)-1,max(0,n))]
class Board(Stack):
    def __init__(self):
        super().__init__(BASE,START,END,0,(1920,1080))
    def put(self,name,z,img,keys,trim=True,kind='png'):
        if isinstance(img,np.ndarray):
            if img.ndim==3 and img.shape[2]==4:
                if not img[:,:,3].any():return
                if trim:
                    x,y,w,h=c.boundingRect(img[:,:,3])
                    x=max(0,x-2)
                    y=max(0,y-2)
                    img=img[y:y+h+4,x:x+w+4]
                    keys=[[n,u+x*s,v+y*s,s,a,r] for n,u,v,s,a,r in keys]
                    assert all(k[-1]==0 for k in keys),name
            f=save(ART/(name+'.'+kind),img).relative_to(ROOT).as_posix()
        else:
            f=img
        return self.track(name,f,z,keys)
    def hold(self,name,z,img,start,end,x=0,y=0,a=1.,**opts):
        return self.put(name,z,img,box(start,end,x,y,a),**opts)
    def unique(self,prefix,z,n,img,x=0,y=0,a=1.,**opts):
        return self.hold(prefix+'_'+str(n),z,img,n,end_at(n),x,y,a,**opts)
    def marked(self,name):
        self.dump(name+'.json')
def initial(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))['layers']
def frames(ids):
    return {n:im.copy() for n,im in grab(ids,crop=False)}

def matte(a,k=255):
    return encode([k]*3,a)
def spread(alpha,r):
    return c.dilate(alpha,np.ones((r*2+1,r*2+1),np.uint8))
def shrink(alpha,r):
    return c.erode(alpha,np.ones((r*2+1,r*2+1),np.uint8))
def nmap(t,keys):
    return float(np.interp(t,list(keys.keys()),list(keys.values())))
def show(ids,origin=0,h=1080,bg=0):
    return Scene(['S14/gold/'+k+'.json' for k in ids],origin=origin,h=h,bg=bg)

P=np.float32
FIELD=(1920,1080)
MATS=BASE/'material'
TRACK=BASE/'camera'
STUDY=BASE/'study'
for folder in (MATS,TRACK,STUDY):folder.mkdir(parents=True,exist_ok=True)
def coords(h=1080,w=1920):
    y,x=np.indices((h,w),np.float32)
    return x,y
def mat(dx=0.,dy=0.):
    return np.float64([[1.,0.,dx],[0.,1.,dy],[0.,0.,1.]])
def warp(pic,M,output=FIELD,border=c.BORDER_CONSTANT,interp=c.INTER_LINEAR):
    return c.warpPerspective(pic,M,output,flags=interp,borderMode=border)
def points(M,p):
    value=P(p)
    return c.perspectiveTransform(value.reshape(-1,1,2),M).reshape(value.shape)
def timed(table,n):
    keys=sorted(table)
    if n<=keys[0]:return P(table[keys[0]])
    if n>=keys[-1]:return P(table[keys[-1]])
    i=int(np.searchsorted(keys,n))
    start,end=keys[i-1],keys[i]
    t=(float(n)-start)/(end-start)
    return P(table[start])*(1.-t)+P(table[end])*t
def map_grid(w,h,func,dx=0.,dy=0.,drop=10.):
    ww,hh=max(5,round(w/drop)),max(5,round(h/drop))
    xx,yy=coords(hh,ww)
    src=np.stack(((xx+.5)*w/ww-.5+dx,(yy+.5)*h/hh-.5+dy),axis=2)
    return c.resize(P(func(src)),(w,h),interpolation=c.INTER_CUBIC)

def carry(pic,known):
    current=np.float32(known).copy()
    light=pic.astype('float32')*current[:,:,None]
    levels=[]
    while min(current.shape)>3:
        levels.append((current,light))
        current=c.pyrDown(current)
        light=c.pyrDown(light)
    base=light.sum((0,1))/max(.00001,float(current.sum()))
    result=np.zeros_like(light)+base
    for weight,pigment in reversed(levels):
        value=pigment/np.maximum(.0001,weight[:,:,None])
        gain=smooth((weight-.012)/.76)
        rest=c.pyrUp(result,dstsize=(weight.shape[1],weight.shape[0]))
        result=rest+(value-rest)*gain[:,:,None]
    return result
def wash_through(pic,known,radius=12.):
    mask=np.float32(known)
    values=carry(pic,known)
    over=blur(values,radius)
    g=blur(mask,radius*.42)
    return over+(values-over)*g[:,:,None]

WIDTH,HEIGHT=1920,556
PLATE=(WIDTH,HEIGHT)
TOP=262
BOTTOM=818
def crop(f):return f[TOP:BOTTOM]
def whole(ids):
    return grab(ids,crop=False)
def shots(ids):
    return ((n,crop(f).copy()) for n,f in whole(ids))
def distinct(a=START,b=END):
    return [i for i in range(a,b+1) if i not in HOLDS]
def still(n):
    return next(iter(shots([n])))[1]
def screen(ids):
    return show(ids,origin=TOP,h=HEIGHT)
def grey(f):
    return c.cvtColor(f,c.COLOR_BGR2GRAY)
def down(img,x=2):
    return c.resize(img,(img.shape[1]//x,img.shape[0]//x),interpolation=c.INTER_AREA)
