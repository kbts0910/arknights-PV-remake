"""Camera speed, shutter and focus by lens. The critical path compares
the simulated directional integration to edges away from the lettering.
"""
from boards import *
RUNS=[(4122,4128),(4129,4184),(4185,4195),(4196,4209),(4210,4228),(4229,4281),(4282,4327)]
def before_after(n):
    a,b=next((u,v) for u,v in RUNS if u<=n<=v)
    seq=[m for m in range(a,b+1) if m not in HOLDS]
    idx=seq.index(surface_at(n))
    return seq[max(0,idx-1)],seq[min(len(seq)-1,idx+1)]
def velocity(tag,n):
    a,b=before_after(n)
    speed=(optics(tag,b)-optics(tag,a))/max(1,beat(b)-beat(a))
    return speed
def offset(tag,n):
    return np.linalg.inv(optics(tag,n))@velocity(tag,n)
def norm(M,wh=FIELD):
    w,h=wh
    p=D([[0.,0.,1.],[w,0.,1.],[w,h,1.],[0.,h,1.]])
    return np.linalg.norm((p@M.T)[:,:2],axis=1).max()
def events(length,maxcount=31,spacing=1.1):
    count=max(1,min(maxcount,int(np.ceil(length/spacing))))
    return (np.arange(count,dtype=np.float32)+.5)/count-.5
def shutter(field,M,scale):
    width,height=field.shape[1],field.shape[0]
    distance=norm(M*scale,(width,height))
    if distance<.99:return field
    d=M*scale
    x,y=d[:2,2]
    # For long moving exposures, integrate in the dominant direction
    # of the smear after shearing the transparent surface.
    if distance>17. and abs(d[0,0])<.0005:
        u,v=(x,y)
        swap=abs(x)<abs(y)
        if swap:u,v=v,u
        sign=v/u
        L=int(np.ceil(abs(u)))
        if L%2==0:L+=1
        if abs(sign)<.004:
            return c.blur(field,(1,L) if swap else (L,1),borderType=c.BORDER_REPLICATE)
        T=D([[1.,0.,0.],[-sign,1.,0.]])
        if swap:T=T[::-1,:][:,[1,0,2]]
        desk=0 if swap else 1
        T[desk,2]=max(0.,sign*(height if swap else width))+2
        edge=int(np.ceil(abs(sign)*(height if swap else width)))+4
        size=(width+edge,height) if swap else (width,height+edge)
        picture=c.warpAffine(field,T,size,borderMode=c.BORDER_REPLICATE)
        picture=c.blur(picture,(1,L) if swap else (L,1),borderType=c.BORDER_REPLICATE)
        return c.warpAffine(picture,c.invertAffineTransform(T),(width,height),borderMode=c.BORDER_REPLICATE)
    offsets=events(distance,29,1.27)
    total=np.zeros_like(field,dtype=np.float32)
    for k in offsets:
        X=np.eye(3)+k*M*scale
        total+=c.warpAffine(field,X[:2],(width,height),borderMode=c.BORDER_REPLICATE)
    return u8(total/len(offsets))
SMALL=(640,360)
def fit(tag,n,atlas):
    center=optics(tag,n)
    A=tr(1./3.,-1./3.,-1./3.)
    base=A@center
    speed=A@velocity(tag,n)
    q=warp(atlas,base,SMALL,c.BORDER_REPLICATE)
    yield 0.,q
    picture=P(q)
    for step in range(1,17):
        for d in (-1.,1.):
            T=base+speed*(d*step/36.)
            picture+=warp(atlas,T,SMALL,c.BORDER_REPLICATE)
        yield (step+.5)/18.,u8(picture/(1.+2*step))
def tiny(pic):return c.resize(pic,SMALL,interpolation=c.INTER_AREA)
def edges(m):return P(m)-P(blur(m,2.65))
def score(target,weight,photo):
    err=np.abs(target-edges(photo))
    return np.sum(np.minimum(err,33.)*weight)/max(.01,weight.sum())
def test():
    rows=[]
    old=None
    for n,pic in grab(range(4127,4328),crop=False):
        if n in HOLDS:continue
        tag=scope(n)
        if tag!=old:
            old=tag
            img=mono(blur(canvas(tag),.68))
        base=tiny(mono(pic))
        target=edges(base)
        masks=P(tiny(255-reject(n,pic))>252)
        masks[:,:67]=masks[:,573:]=0.
        pairs=list(fit(tag,n,img))
        err=[score(target,masks,f) for _,f in pairs]
        j=int(np.argmin(err))
        value,q=pairs[j]
        mse=float(np.sum(masks*c.absdiff(base,q))/max(.01,masks.sum()))
        delta=offset(tag,n)
        span=norm(delta,dims(tag))
        row=[n,value,span,span*value,*values(delta),err[0],err[j],mse]
        rows.append(row)
        print(n,np.round(row[1:],2).tolist(),flush=True)
    np.savetxt(TRACK/'shutter.csv',D(rows),delimiter=',',fmt='%.8f',
        header='frame,duty,step,length,ds,dx,dy,initial,edge,mae')
if __name__=='__main__':test()
