"""Motion, cut and optical registration survey for the siege painting.
Feature tracking suppresses the white ornaments at the sides and the
largest lyrics. Repeated exposures are measured before motion analysis.
"""
from painter import *
import csv
REF=4310
STOPS=[4117,4118,4121,4122,4124,4127,4128,4129,4130,4131,4132,4133,4136,4139,4143,4147,4151,4155,4160,4166,4176,4184,4188,4194,4200,4209,4210,4212,4216,4222,4226,4228,4229,4232,4236,4240,4245,4251,4255,4259,4266,4273,4281,4282,4284,4287,4293,4297,4301,4310,4319,4326,4327,4328]
FINE=(960,540)
D=np.float64
def neutral(p):
    b,g,r=c.split(p)
    low=c.min(c.min(b,g),r)
    return c.bitwise_and(c.compare(low,201,c.CMP_LT),c.compare(g,230,c.CMP_LT))
def sample(img):
    small=c.resize(img,FINE,interpolation=c.INTER_AREA)
    gray=c.cvtColor(small,c.COLOR_BGR2GRAY)
    permitted=shrink(neutral(small),5)
    permitted[:,:106]=permitted[:,854:]=0
    permitted[:11]=permitted[-11:]=0
    return gray,permitted
def correspond(previous,current):
    a,p=previous
    b,q=current
    seeds=c.goodFeaturesToTrack(a,830,.002,8.,mask=p,blockSize=5)
    if seeds is None or len(seeds)<8:return np.zeros((0,4),np.float32)
    settings=dict(winSize=(25,25),maxLevel=3,criteria=(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,32,.014))
    target,okay,loss=c.calcOpticalFlowPyrLK(a,b,seeds,None,**settings)
    back,ok2,loss2=c.calcOpticalFlowPyrLK(b,a,target,None,**settings)
    keep=((okay>0)&(ok2>0)&(loss<32.)&(loss2<32.))[:,0]
    keep&=np.linalg.norm(seeds-back,axis=2)[:,0]<2.15
    x,y=np.int32(np.rint(target[:,0])).T
    keep&=q[np.clip(y,0,539),np.clip(x,0,959)]>0
    return np.concatenate([seeds[keep,0],target[keep,0]],axis=1)*2.+.5
def similarity(pairs,tol=3.):
    if len(pairs)<4:return np.eye(3),0,88.
    a,b=pairs[:,:2].copy(),pairs[:,2:].copy()
    T,k=c.estimateAffinePartial2D(a,b,method=c.RANSAC,ransacReprojThreshold=tol,maxIters=3200,confidence=.999)
    if T is None:return np.eye(3),0,88.
    H=np.eye(3);H[:2]=T
    use=k[:,0].astype(bool)
    off=np.linalg.norm(points(H,a[use])-b[use],axis=1)
    return H,int(use.sum()),float(np.median(off))
def components(M):
    x,y=M[:2,2]
    a,b=M[0,:2]
    return [np.hypot(a,b),np.degrees(np.arctan2(b,a)),x,y]
def board(panels,keys):
    for i in range(0,len(keys),12):
        tiles=[panels[key] for key in keys[i:i+12]]
        while len(tiles)<12:tiles.append(np.zeros_like(tiles[0]))
        save(STUDY/f'contact_{keys[i]}.jpg',np.vstack([np.hstack(tiles[j:j+3]) for j in range(0,12,3)]))
def survey():
    panels={}
    out=[]
    previous=None
    previous_frame=None
    pairs_all={}
    for n,im in grab(range(START-1,END+2),crop=False):
        current=sample(im)
        if previous is not None:
            delta=float(c.absdiff(im,previous_frame).mean())
            pairs=correspond(previous,current)
            H,count,res=similarity(pairs)
            pairs_all[str(n)]=pairs
            center=points(H,[[960.,540.]])[0]-P([960.,540.])
            row=[n,delta,*im.mean((0,1)),len(pairs),count,res,*components(H),*center]
            out.append(row)
            if n%9==0 or count<40 or delta<1.:print(n,round(delta,3),count,np.round(row[8:],3).tolist(),flush=True)
        if n in STOPS:
            tile=c.resize(im,(448,252),interpolation=c.INTER_AREA)
            c.putText(tile,str(n),(7,22),c.FONT_HERSHEY_SIMPLEX,.6,(89,191,228),2,c.LINE_AA)
            panels[n]=tile
        previous=current
        previous_frame=im.copy()
    np.savetxt(TRACK/'survey.csv',np.asarray(out),delimiter=',',fmt='%.8f',header='frame,delta,b,g,r,seeds,count,error,scale,roll,x,y,dx,dy')
    np.savez_compressed(TRACK/'steps.npz',**pairs_all)
    board(panels,STOPS)
if __name__=='__main__':survey()
