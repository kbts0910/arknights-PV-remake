"""Unweave the blue perimeter and the copper/gold flare from the flag."""
from halo import *
def frost(n,b):
 pred=chroma(n)
 # A separate diagnostic signature for the cool and copper states.
 if n>1861:pred=.75*pred+.25*c.GaussianBlur(pred,(0,0),5.)
 return pred
def bridge(pic,mask,n):
 # Coarse concealment at the brush core, detailed correction along its edge.
 h,w=mask.shape
 small=c.resize(pic,(w//4,h//4),interpolation=c.INTER_AREA)
 mask=c.dilate(mask,np.ones((7,7),'uint8'))
 hole=c.resize(mask,(w//4,h//4),interpolation=c.INTER_AREA)
 sample=c.inpaint(small,np.uint8(hole>14),3,c.INPAINT_NS)
 blurred=c.resize(sample,(w,h),interpolation=c.INTER_CUBIC).astype('float32')
 # Extend the weft from both sides. Limit the reach on the horizontal
 # sections of the ring to keep the pole's bright point out of the upper edge.
 valid=mask<128
 L=np.maximum.accumulate(np.where(valid,FX0,-1),axis=1).astype('int32')
 R=np.minimum.accumulate(np.where(valid,FX0,w)[:,::-1],axis=1)[:,::-1].astype('int32')
 delta=R-L
 ok=unit((195-delta)/80.)*((L>=0)&(R<w))
 t=unit((FX0-L)/np.maximum(1.,delta))
 row=np.arange(h)[:,None]
 a=pic[row,np.clip(L,0,w-1)].astype('float32')
 b=pic[row,np.clip(R,0,w-1)].astype('float32')
 linear=a+(b-a)*t[:,:,None]
 linear=c.GaussianBlur(linear,(5,11),2.5)
 brush=blurred+(.16*ok[:,:,None])*(linear-blurred)
 # Directional linen grain follows the highlight instead of the isolated ring.
 shift=.64*(hold(n)-1852)
 fibres=np.sin(.86*(FX0+.22*FY+shift))*np.sin(1.12*(FY-.29*FX0-shift))
 noise=np.random.default_rng(5831).normal(size=mask.shape).astype('float32')
 gain=unit((brush[:,:,2]-18.)/76.)
 brush+=(gain*(fibres*7.5+noise*3.5))[:,:,None]
 return brush
def wing_tone(n,field):
 # Sample paint along the travelling edge of the wing. This bend crosses the
 # brightest part of the ring. Guide the missing fibres along the local angle.
 samples=[1860,1864,1871,1879,1886,1893,1897]
 topL=np.interp(n,samples,[362,311,279,255,232,216,224])
 topR=np.interp(n,samples,[393,321,301,272,249,220,204])
 botL=np.interp(n,samples,[387,336,306,273,255,234,238])
 botR=np.interp(n,samples,[511,444,430,403,370,349,342])
 y,x=FY[:511,:264],FXX[:511,:264]
 t=unit((x-571.)/228.)
 lo=topL+(topR-topL)*t;hi=botL+(botR-botL)*t
 ratio=unit((y-lo)/np.maximum(hi-lo,1.))
 yl=(1.-ratio)*topL+ratio*botL+np.minimum(0.,y-lo)+np.maximum(0.,y-hi)
 yr=(1.-ratio)*topR+ratio*botR+np.minimum(0.,y-lo)+np.maximum(0.,y-hi)
 local=c.GaussianBlur(field[:511,:264],(9,7),2.)
 left=c.remap(local,np.full_like(t,19.),yl.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
 right=c.remap(local,np.full_like(t,247.),yr.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
 return left+(right-left)*t[:,:,None]
def isolate(n,im,home):
 clean=remove_words(n,im)
 pic=clean[:,FX:FX+FW]
 field=pic.astype('float32')
 a=contour(n,clean,home)
 # The black filament is a tiny chromatic halo around the high-contrast paper.
 # Extend by two pixels for interpolation, keeping the opposite side separate.
 s=c.dilate(np.uint8(a>.15)*255,np.ones((5,5),'uint8'))
 splash=c.GaussianBlur(s.astype('float32')/255.,(5,5),.8)
 pred=chroma(n)
 b,g,r=c.split(field)
 ringlight=unit((b-8.)/np.maximum(5.,pred[:,:,0]-8.)*1.2)
 if n<1859:ringlight*=unit((b-.58*r+2.)/np.maximum(5.,pred[:,:,0]*.31))
 else:ringlight*=unit((b-.34*r)/52.)
 k=unit(np.maximum(a,splash*ringlight*1.18))
 backing=bridge(pic,s,n)
 if n>=1860:
  y,x=FY[:511,:264],FXX[:511,:264]
  restore=unit((x-583.)/40.)*unit((797.-x)/32.)*unit((y-147.)/43.)*unit((474.-y)/40.)
  est=wing_tone(n,field)
  backing[:511,:264]+=(est-backing[:511,:264])*(.91*restore[:,:,None])
  frac=unit((b-123.)/35.)*unit((g-166.)/28.)
  k[:511,:264]=np.maximum(k[:511,:264],(unit(splash*1.08)*frac)[:511,:264]*restore)
 under=field+(backing-field)*k[:,:,None]
 # Smallest alpha with a physically printable positive colour.
 required=np.maximum(np.max((field-under)/np.maximum(1.,255.-under),axis=2),
                     np.max((under-field)/np.maximum(1.,under),axis=2))
 alpha=unit(np.maximum(required,a))
 # Infer foreground premultiplied colour then regularize fragile grain at the rim.
 local=under+(field-under)/np.maximum(alpha[:,:,None],.035)
 guide=frost(n,pic)
 local+=(guide-local)*(.042*unit(1.-a))[:,:,None]
 tex=np.dstack((u8(local),u8(255*alpha)))
 tex[tex[:,:,3]<2]=0
 clean[:,FX:FX+FW]=u8(under)
 return clean,tex
def studies():
 home=read(R/'perimeter.png').astype('float32')/255.
 ids=[1834,1849,1854,1858,1861,1862,1866,1877,1886,1897]
 rows=[]
 for n,b in active(ids):
  clean,tex=isolate(n,b,home)
  flame=u8(8.+(tex[:,:,:3].astype('float32')-8.)*tex[:,:,3:]/255.)
  tile=np.hstack([fit(clean[:,:1550],.43),fit(flame,.43)])
  c.putText(tile,str(n),(14,29),0,.74,(133,170,242),1,c.LINE_AA)
  rows.append(tile)
  if len(rows)==5:
   save(R/('Separation'+str(n)+'.jpg'),np.vstack(rows));rows=[]
if __name__=='__main__':studies()
