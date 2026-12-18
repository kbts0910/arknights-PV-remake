"""Recover camera offsets in passages with too few corners to track.
Estimate the translation from several neighbouring views after the
large scale changes have been removed.
"""
from lenses import *
def highpass(image):
    if image.ndim==2:y=P(image)
    else:y=P(mono(image))
    a=blur(y,.79)-blur(y,5.)
    return a/np.sqrt(36.+blur(a*a,13.))
def gray_and_valid(image,n):
    U=mono(image)
    valid=np.ones_like(U)*255
    vv=U>202
    if 4122<=n<=4126:
        vv[:]=False
        y=image[:,:,0]
    else:
        vv&=image.min(2)>181
        y=U
    valid[spread(np.uint8(vv),7)>0]=0
    valid[:,:219]=0
    valid[:,1707:]=0
    if n>=4300:valid[649:,181:1520]=0
    if 4230<=n<=4281:valid[810:,0:427]=0
    if 4253<=n<=4281:valid[418:675]=0
    if 4160<=n<=4226:valid[:249]=0;valid[791:]=0
    return y,valid
def reduced(pic,mask,M,shape):
    y=P(warp(pic,M,shape,c.BORDER_REPLICATE))
    q=warp(mask,M,shape)
    return highpass(y),P(q>222)
def evidence(target,known,scale):
    return np.sqrt(blur(target*target*known,scale))
def estimate(ref,current,guess,range_x=150,range_y=210,scale=4):
    size=(1920//scale,1080//scale)
    S=tr(1./scale,.5/scale-.5,.5/scale-.5)
    a,x=reduced(*ref,S@guess,size)
    b,y=reduced(*current,S,size)
    nx,ny=int(range_x/scale),int(range_y/scale)
    def pad(im):return c.copyMakeBorder(im,ny,ny,nx,nx,c.BORDER_CONSTANT)
    def corr(src,goal):return c.matchTemplate(pad(P(goal)),P(src),c.TM_CCORR)
    sum_x=corr(x*a*a,y)
    sum_y=corr(x,y*b*b)
    cross=corr(x*a,y*b)
    denom=np.sqrt(np.maximum(0.,sum_x)*np.maximum(0.,sum_y))
    match=cross/np.maximum(.25*float(np.max(denom)),denom+.01)
    v=float(match.max())
    j,i=np.unravel_index(np.argmax(match),match.shape)
    def fractional(row,j):
        if 0<j<len(row)-1:
            r,p,q=row[j-1:j+2]
            return float(np.clip(.5*(r-q)/min(-.001,q+r-2*p),-.5,.5))
        return 0.
    dx=scale*(i+fractional(match[j],i)-nx)
    dy=scale*(j+fractional(match[:,i],j)-ny)
    return D([dx,dy]),v
def adjust(ref,current,guess,rx=150,ry=210):
    loc,v=estimate(ref,current,guess,rx,ry)
    M=mat(*loc)@guess
    extra,q=estimate(ref,current,M,10,10,2)
    return loc+extra,v,q
CASES=[
 (4327,[4229,4230,4232,4235,4240,4245,4250,4253,4255,4260,4265,4272,4278,4281]),
 (4282,[4122,4124,4127,4128,4129,4130,4131,4132,4133,4136,4143,4172,4185,4195,4200,4209]),
 (4209,[4210,4211,4213,4216,4219,4222,4223,4225,4226,4227,4228]),
 (4310,[4282,4283,4284,4285,4290,4297,4308,4317,4325,4327])]
def inspect():
    poses=load_table(TRACK/'prelim.csv')
    output=[]
    for ref,ids in CASES:
        a=gray_and_valid(frames([ref])[ref],ref)
        for n,f in grab(ids,crop=False):
            b=gray_and_valid(f,n)
            guess=poses[n]@np.linalg.inv(poses[ref])
            xy,peak,q=adjust(a,b,guess,260,280)
            output.append([ref,n,*xy,peak,q])
            print(ref,n,np.round(xy,3).tolist(),round(peak,3),round(q,3),flush=True)
    np.savetxt(TRACK/'anchor.csv',D(output),delimiter=',',fmt='%.8f',header='reference,pose,dx,dy,score,refined')
if __name__=='__main__':inspect()
