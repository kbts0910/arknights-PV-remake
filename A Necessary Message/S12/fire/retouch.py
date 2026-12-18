"""Hand-tuned blending masks between the inactive edges of each
magnification. The smooth coverage excludes negative letter silhouettes.
"""
from boards import *
def aligned(tag,donor):
    return warp(canvas(donor),glass(tag)@np.linalg.inv(glass(donor.removesuffix('_final'))),dims(tag),
                border=c.BORDER_REPLICATE,interp=c.INTER_CUBIC)
def xy(image):
    h,w=image.shape[:2]
    return np.arange(w,dtype=P)[None,:],np.arange(h,dtype=P)[:,None]
def cover(pos,a,b,c,d):
    return smooth((pos-a)/(b-a))*smooth((d-pos)/(d-c))
def seam(pix,base,mask,margin=42.):
    mask=unit(mask)
    h,w=mask.shape
    if margin>0:
        # Low-frequency stain extends through the soft join while
        # preserving local highlights from the adjacent lens.
        down=(max(6,w//8),max(6,h//8))
        def smaller(z):return blur(c.resize(z,down,interpolation=c.INTER_AREA),margin/8.)
        den=smaller(mask)
        for j in range(3):
            to=P(pix[:,:,j])-P(base[:,:,j])
            delta=smaller(to*mask)/np.maximum(den,.09)
            k=c.resize(delta,(w,h),interpolation=c.INTER_CUBIC)
            base[:,:,j]=u8(P(base[:,:,j])+k*(.34+.66*mask))
    return c.blendLinear(pix,base,mask,1.-mask)
def touch_profile():
    pic=canvas('profile')
    x,y=xy(pic)
    base=aligned('profile','turn_final')
    # The type never crosses the centre of these two cut-ins.
    keep=smooth((x-199.)/210.)*smooth((2840.-x)/219.)*cover(y,256.,432.,1182.,1305.)
    fix=cover(x,724.,873.,2191.,2315.)*cover(y,468.,604.,1074.,1210.)
    result=seam(pic,base,np.maximum(fix,keep))
    save(material('profile_final'),result)
def touch_iris():
    pic=canvas('iris')
    x,y=xy(pic)
    base=aligned('iris','profile_final')
    keep=cover(x,1165.,1665.,2988.,3284.)*cover(y,370.,688.,1358.,1550.)
    keep*=smooth((y+.33*x-801.)/208.)
    fresh=seam(pic,base,keep,95.)
    save(material('iris_final'),fresh)
def edge():
    pic=canvas('fortress')
    x,y=xy(pic)
    # The left wall only enters in a fast swing and carries a dark
    # shadow. Extend its masonry normal across the unpainted sliver.
    lift=np.interp(np.arange(pic.shape[0]),[0,285,655,1117,1290,1534,1900,2304,2390],
          [218,230,240,205,595,810,875,1020,1020]).astype(np.float32)
    shift=smooth((y-1145.)/219.)
    brick=smooth((y-370.)/300.)*(1.-shift)
    right=lift[:,None]
    pad=smooth((right+110.-x)/205.)
    u=np.maximum(x,2.*right-x)
    v=y+np.sin(x/112.)*14.+3.*np.sin(y/97.)
    u+=17.*np.sin(y/49.+x/181.)
    sample=c.remap(pic,u,v,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
    sample=c.resize(c.resize(sample,(436,373),interpolation=c.INTER_AREA),dims('fortress'),interpolation=c.INTER_CUBIC)
    sample=u8(P(sample)*(.91+.085*brick)[:,:,None])
    pic=c.blendLinear(pic,sample,1.-pad,pad)
    save(material('fortress_final'),pic)
def fill():
    # F4310 sky seam outside the tower. Preserve the sun and its inked
    # edges; reduce only the broad dry fill in grey shadow.
    for tag in ('camp','turn'):
        pic=canvas(tag)
        A=P(WORLD@np.linalg.inv(glass(tag)))
        x,y=xy(pic)
        x=A[0,0]*x+A[0,2]
        y=A[0,0]*y+A[1,2]
        mask=cover(x,730.,965.,1712.,1825.)*cover(y,105.,175.,323.,393.)
        under=c.resize(pic,None,fx=.12,fy=.12,interpolation=c.INTER_AREA)
        under=blur(under,2.7)
        soft=c.resize(under,dims(tag),interpolation=c.INTER_CUBIC)
        pic=c.blendLinear(pic,soft,1.-mask,mask)
        save(material(tag+'_final'),pic)
def inspect(tag):
    if tag=='blade':return canvas(tag)
    return canvas(tag+'_final')
if __name__=='__main__':
    fill()
    touch_profile()
    touch_iris()
    edge()
