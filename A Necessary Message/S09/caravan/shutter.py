"""Measure exposure length against the edge distribution of the painted poses.
The shutter opens and closes around the moving camera. During the rapid
pull-back, lens breathing must remain radial and the centre must stay put.
"""
from rail import *
def before_after(i,n):
    seq=[m for m in phases(i) if m not in HOLDS]
    idx=seq.index(surface_at(n))
    return seq[max(0,idx-1)],seq[min(len(seq)-1,idx+1)]
def velocity(i,n):
    a,b=before_after(i,n)
    speed=(optics(i,b)-optics(i,a))/max(1,beat(b)-beat(a))
    if n==3548 or i<2:speed*=0.
    return speed
def offset(i,n):
    return np.linalg.inv(optics(i,n))@velocity(i,n)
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
    if distance<.95:return field
    offsets=events(distance,41,1.15)
    total=np.zeros_like(field,dtype=np.float32)
    for k in offsets:
        X=np.eye(3)+k*M*scale
        total+=c.warpAffine(field,X[:2],(width,height),borderMode=c.BORDER_REPLICATE)
    return u8(total/len(offsets))
def fit(i,n,atlas):
    center=optics(i,n)
    A=transform(1./3.,-1./3.,-1./3.)
    view=(640,272)
    base=A@center
    speed=A@velocity(i,n)
    q=warp(atlas,base,view,c.BORDER_REPLICATE)
    if n==3548:return [(0.,q)]
    # Approximate a symmetric box for a sequence of test shutters.
    values=[(0.,q)]
    picture=P(q)
    for step in range(1,17):
        for dir in (-1.,1.):
            T=base+speed*(dir*step/36.)
            picture+=warp(atlas,T,view,c.BORDER_REPLICATE)
        values.append(((step+.5)/18.,u8(picture/(1.+2*step))))
    return values
def tiny(pic):
    return c.resize(c.cvtColor(pic,c.COLOR_BGR2GRAY),(640,272),interpolation=c.INTER_AREA)
def edges(m):
    return P(m)-P(blur(m,2.25))
def score(target,weight,photo):
    err=np.abs(target-edges(photo))
    return np.sum(np.minimum(err,33.)*weight)/weight.sum()
def test_weights(n):
    arr=np.ones((272,640),np.float32)
    arr[:5]=arr[-5:]=0.
    arr[:,:123]=arr[:,506:]=0.
    arr[209:259,342:]=0.
    return arr
def read_blur(rows,n):
    key=min(rows,key=lambda k:abs(k-n))
    return rows[key]
def blend_weight(frame,a,b):
    keep=test_weights(None)
    peak=(P(b)-P(a))
    ideal=P(frame)-P(a)
    keep*=np.abs(peak)>38.
    alpha=float(np.sum(keep*ideal*peak)/max(.01,np.sum(keep*peak*peak)))
    zones=(0,211,366,640)
    dist=[]
    for l,r in zip(zones,zones[1:]):
        mask=keep[:,l:r]
        p=peak[:,l:r]
        q=ideal[:,l:r]
        dist.append(float(np.sum(mask*p*q)/max(.1,np.sum(mask*p*p))))
    return alpha,dist
def test():
    sample={i:c.cvtColor(blur(read(texture(i,'join')),.85),c.COLOR_BGR2GRAY) for i in range(2,5)}
    out=[]
    for n,img in grab(range(3485,3549),crop=False):
        if n in HOLDS:continue
        base=tiny(img[132:948])
        target=edges(base)
        masks=test_weights(n)
        shots=[i for i in range(2,5) if n in phases(i)]
        choices=[fit(i,n,sample[i]) for i in shots]
        if len(shots)==1:
            pairs0=choices[0]
            err=[score(target,masks,pic) for _,pic in pairs0]
            j=int(np.argmin(err))
            shutter_time,q=pairs0[j]
            i=shots[0]
            mse=float(np.sum(masks*c.absdiff(base,q))/masks.sum())
            k=offset(i,n)
            out.append([i,n,shutter_time,1.,*fields(k),err[0],err[j],mse])
            print(n,'exposure',round(shutter_time,2),'span',round(shutter_time*norm(k,SIZES[i]),2),'edge',round(err[0],2),round(err[j],2),'ave',round(mse,2),flush=True)
        else:
            a,b=choices
            i,j=shots
            alpha,dist=blend_weight(base,a[7][1],b[7][1])
            alpha=float(np.clip(alpha,.00,1.))
            accum=[]
            for u in range(1,len(a),2):
                for v in range(1,len(b),2):
                    expected=c.addWeighted(a[u][1],1.-alpha,b[v][1],alpha,0.)
                    grade=score(target,masks,expected)
                    accum.append((grade,u,v))
            grade,u,v=min(accum)
            mix=c.addWeighted(a[u][1],1.-alpha,b[v][1],alpha,0.)
            mse=float(np.sum(masks*c.absdiff(base,mix))/masks.sum())
            out.extend([[i,n,a[u][0],1.,*fields(offset(i,n)),grade,grade,mse],
                        [j,n,b[v][0],alpha,*fields(offset(j,n)),grade,grade,mse]])
            print(n,'overlap',round(alpha,3),np.round(dist,2).tolist(),round(a[u][0],2),round(b[v][0],2),round(mse,2),flush=True)
    np.savetxt(TRACK/'shutter.csv',D(out),delimiter=',',header='i,frame,length,blend,ds,dx,dy,initial,score,average',fmt='%.8f')
if __name__=='__main__':test()
