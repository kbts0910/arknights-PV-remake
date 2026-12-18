"""Subcell registration of neighbouring woven cloth samples.

The anchor mesh carries the large motion. On each flap independently, match
torn paint and weave features within a bounded neighbourhood in material
space. Suppress displacement where the registration error increases.
"""
from board import *
def match_warp(a,b,t,strength=.82):
    if strength<=0.:return c.addWeighted(a,1.-t,b,t,0.)
    h,w=a.shape[:2]
    # Surface samples are premultiplied. Treat the transparent portion as
    # a dim achromatic field while measuring the printed crest.
    size=(round(w/2.85),round(h/2.85))
    def contrast(im):
        q=c.resize(im,size,interpolation=c.INTER_AREA)
        v=q[:,:,1]*1.71+q[:,:,2]*.64+38.*(1.-q[:,:,3]/255.)
        return u8(v)
    p,q=contrast(a),contrast(b)
    a0=c.GaussianBlur(p,(3,3),.56)
    b0=c.GaussianBlur(q,(3,3),.56)
    flow=c.calcOpticalFlowFarneback(a0,b0,None,.5,3,15,3,5,1.15,0)
    y,x=np.indices(p.shape,dtype='float32')
    s=c.remap(b0,x+flow[:,:,0],y+flow[:,:,1],c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    before=blur(c.absdiff(a0,b0).astype(np.float32),2.5)
    after=blur(c.absdiff(a0,s).astype(np.float32),2.5)
    support=smooth((before-after+.6)/np.maximum(1.65,before*.36))
    support*=smooth((before-.75)/2.65)
    falloff=1.-smooth((np.hypot(flow[:,:,0],flow[:,:,1])-5.25)/6.1)
    flow*=blur(support*falloff,2.6)[:,:,None]*strength
    flow[:,:,0]*=w/size[0]
    flow[:,:,1]*=h/size[1]
    flow=c.resize(flow,(w,h),interpolation=c.INTER_CUBIC)
    y,x=np.indices((h,w),np.float32)
    left=c.remap(a,x-t*flow[:,:,0],y-t*flow[:,:,1],c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    right=c.remap(b,x+(1.-t)*flow[:,:,0],y+(1.-t)*flow[:,:,1],c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    return c.addWeighted(left,1.-t,right,t,0.)
