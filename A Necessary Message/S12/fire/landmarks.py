"""Sparse registration between details of the common illustration.
The broad tableau at F4310 is the world coordinate system. Candidate
matches are restricted to unlettered pigment.
"""
from survey import *
HOME=[4124,4127,4128,4130,4132,4134,4136,4139,4143,4151,4159,4166,4172,4178,
      4185,4191,4195,4200,4205,4209,4211,4216,4221,4225,4229,4232,4235,4240,
      4246,4251,4255,4260,4265,4272,4279,4281,4282,4285,4290,4295,4300,4305,
      4310,4317,4325,4328]
def describe(n,image):
    gray=c.cvtColor(image,c.COLOR_BGR2GRAY)
    m=neutral(image)
    if n<4127:m[:]=255
    else:m=shrink(m,7)
    m[:,:171]=m[:,1749:]=0
    m[:12]=m[-12:]=0
    if 4164<=n<=4227:m[:242,234:1735]=0;m[804:,201:1720]=0
    if 4253<=n<=4281:m[418:694]=0;m[693:,1351:]=0
    if 4305<=n<=4327:m[650:1050,153:1425]=0
    grey=c.createCLAHE(clipLimit=1.55,tileGridSize=(12,7)).apply(gray)
    sift=c.SIFT_create(nfeatures=3100,contrastThreshold=.021,edgeThreshold=13)
    kp,desc=sift.detectAndCompute(grey,m)
    if desc is None:return np.empty((0,2),np.float32),np.empty((0,128),np.float32)
    # RootSIFT stabilises the warm flash on the blade.
    desc=np.sqrt(desc/np.maximum(1.,desc.sum(1,keepdims=True)))
    return P([k.pt for k in kp]),P(desc)
def match(A,B,ratio=.79):
    p,d=A
    q,e=B
    if min(len(d),len(e))<6:return np.empty((0,4),np.float32)
    candidate=c.BFMatcher(c.NORM_L2).knnMatch(d,e,k=2)
    pairs=np.int32([[a.queryIdx,a.trainIdx] for a,b in candidate if a.distance<b.distance*ratio])
    if len(pairs)==0:return np.empty((0,4),np.float32)
    return np.hstack((p[pairs[:,0]],q[pairs[:,1]]))
def analyze():
    bank={}
    for n,frame in grab(HOME,crop=False):
        bank[n]=describe(n,frame)
        print('look',n,len(bank[n][0]),flush=True)
    cases=[]
    points={}
    for idx,n in enumerate(HOME):
        candidates=[REF,4282]
        if n<4133:candidates.extend([4127,4134,4232])
        if 4133<=n<=4225:candidates.extend([4172,4195,4209,4216])
        if 4229<=n<=4281:candidates.extend([4235,4251,4272])
        if idx:candidates.append(HOME[idx-1])
        for anchor in sorted(set(candidates)):
            if anchor==n:continue
            values=match(bank[anchor],bank[n])
            M,count,err=similarity(values,4.2)
            params=components(M)
            cases.append([anchor,n,len(values),count,err,*params])
            if count>=4:
                points[f'{anchor}_{n}']=values
                if anchor in (REF,4282) or count>42:print('fit',anchor,n,count,round(err,2),np.round(params,3).tolist(),flush=True)
    np.savetxt(TRACK/'landmarks.csv',np.asarray(cases),delimiter=',',fmt='%.8f',header='anchor,frame,seeds,count,error,scale,roll,x,y')
    np.savez_compressed(TRACK/'landmarks.npz',**points)
if __name__=='__main__':analyze()
