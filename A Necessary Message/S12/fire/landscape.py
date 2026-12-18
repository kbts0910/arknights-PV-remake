"""Project selected samples onto a single wide work surface.
Each colour sample is weighted by unlettered coverage and optical sharpness.
Weapons, eyes, sky and the tower contribute at different resolutions.
The working surface never appears on a playback track.
"""
from lenses import *
WORLD=tr(1.15,840.,384.)
SIZE=(3416,1944)
SAMPLES={
 4127:.35,4128:.28,4135:.27,4136:.52,4138:.88,4140:1.24,4143:1.72,
 4145:.47,4153:.64,4159:.8,4163:1.12,4168:1.75,4172:2.08,4178:1.93,4184:1.77,
 4185:1.88,4195:2.34,4199:2.18,4205:2.27,4209:2.94,
 4230:.12,4231:.27,4232:.65,4233:.54,4235:.76,4238:.35,4241:1.03,4244:.7,
 4246:.51,4254:.16,4255:.34,4256:.54,4258:1.,4260:1.28,4263:1.55,
 4267:1.69,4270:1.77,4275:1.62,4279:1.18,4281:.56,
 4282:3.80,4283:.91,4285:.31,4288:.23,4291:.47,4294:.82,4299:.79,
 4301:1.23,4304:1.39,4308:1.55,4310:1.76,4315:1.48,4318:1.37,
 4320:1.32,4321:1.26,4323:1.10,4324:1.06,4325:1.,4326:.93,4327:.53}
def thresholds(n):
    area=np.zeros((1080,1920),np.uint8)
    area[:,:256]=255
    area[:,1664:]=255
    if n<=4128:
        if n==4128:area[920:]=255
    elif n<=4165:area[:]=255
    elif n<=4228:
        area[:286]=255
        area[719:]=255
    elif n<=4253:area[:]=255
    elif n<=4281:
        area[274:]=255
        area[:339,1666:]=255
    elif n==4282:area[680:,:394]=255
    elif n<=4299:area[:]=255
    else:area[493:,:1627]=255
    return area
def reject(n,pic):
    # White title interiors, scattered ink, highlights beside the type.
    area=thresholds(n)
    B,G,R=c.split(pic)
    low=c.min(c.min(B,G),R)
    sat=c.subtract(c.max(c.max(B,G),R),low)
    white=((low>173)&(sat<64))|(low>220)
    weak=((low>122)&(sat<29))
    if 4133<=n<=4163 or 4229<=n<4282 or 4283<=n<=4300:
        white|=(weak&(spread(np.uint8(white),8)>0))
    side=(np.arange(1920)[None,:]<248)|(np.arange(1920)[None,:]>1671)
    soft=((low>97)&(sat<31))&(spread(np.uint8(white),11)>0)
    marks=np.uint8(white|(soft&side))*area
    stamps=spread(marks,6)
    pearls=(low>96)&(sat<48)&(spread(stamps,9)>0)
    stamps[pearls]=255
    if n==4282:stamps[738:,:376]=255
    elif n>=4283:
        stamps[795:,:398]=255
        if n>=4295:stamps[694:,:151]=255
        if n==4327:stamps[:,571:1556]=255
    if 4229<=n<=4281:
        stamps[803:,:480]=255
        if n>=4252:stamps[460:,1331:][spread(np.uint8(white),11)[460:,1331:]>0]=255
    if 4129<=n<=4228:
        stamps[722:834,504:1436][low[722:834,504:1436]>130]=255
    if 4167<=n<=4228:
        stamps[725:842,538:1422]=255
    stamps[:4,:]=stamps[-4:,:]=255
    stamps[:,:3]=stamps[:,-3:]=255
    return stamps
def rating(n,img,margin=17.):
    skip=reject(n,img)
    distance=c.distanceTransform(255-skip,c.DIST_L2,3)
    wt=smooth((distance-.8)/margin)
    # Give preference to the centre, where the wandering side flames
    # do not pass through the frame.
    x=np.arange(img.shape[1],dtype=P)[None,:]
    inset=(.21+.79*smooth(np.minimum(x,1920.-x)/246.))
    wt*=inset
    return wt
def limits(M,size):
    x0,y0=np.floor(M[:2,2]).astype(int)
    x1,y1=np.ceil(M[:2,2]+D(FIELD)*M[0,0]).astype(int)
    return max(0,x0),max(0,y0),min(size[0],x1),min(size[1],y1)
def colour(n,pic):
    if n in (4127,4128):
        return u8(P(pic)*P([1.11,1.043,.85])+P([7.,4.,-4.]))
    return pic
class Stitch:
    def __init__(self,M,size):
        self.atlas=M
        self.size=size
        self.deposit=np.zeros((size[1],size[0],3),np.float32)
        self.sum=np.zeros((size[1],size[0]),np.float32)
    def add(self,n,pic,score,correct=True):
        M=self.atlas@np.linalg.inv(lens(n))
        x,y,r,b=limits(M,self.size)
        if x>=r or y>=b:return
        shape=(r-x,b-y)
        H=(mat(-x,-y)@M)[:2]
        weight=rating(n,pic)
        ample=c.warpAffine(weight,H,shape)
        ample*=score**2
        pic=colour(n,pic) if correct else pic
        if M[0,0]<.78:pic=blur(pic,.36/M[0,0])
        sample=c.warpAffine(pic,H,shape,flags=c.INTER_CUBIC)
        ry=np.s_[y:b,x:r]
        self.sum[ry]+=ample
        acc=self.deposit[ry]
        for channel in range(3):acc[:,:,channel]+=sample[:,:,channel]*ample
    def result(self):
        mask=self.sum>.00005
        g=np.maximum(.00005,self.sum)
        for k in range(3):self.deposit[:,:,k]/=g
        return u8(self.deposit),mask
def shared():
    setup=Stitch(WORLD,SIZE)
    for n,frame in grab(SAMPLES,crop=False):
        setup.add(n,frame,SAMPLES[n])
        if n%2==0:print('paint',n,flush=True)
    pic,coverage=setup.result()
    save(material('field_samples'),pic)
    save(material('field_known'),np.uint8(coverage)*255)
    print('covered',round(float(coverage.mean()),4),flush=True)
if __name__=='__main__':shared()
