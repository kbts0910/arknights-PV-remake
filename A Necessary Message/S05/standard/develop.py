"""Optical registration, eye cels and the non-linear falloff of the evening light."""
from light import *
from Studio.layers import draw
BAKED=BORD/'corrected'
PUPILS=range(1716,1723)
# Measured shifts in the first five levels. The centroid is offset by the
# pixel centre of the downsampled defocus, with an extra vertical lens drift.
OFFSET={1716:(7.35,11.25),1717:(4.50,6.52),1718:(2.53,3.89),1719:(1.47,2.47),1720:(.45,1.19)}
def timetable():
 result={}
 for k,l in zip(TINT,TINT[1:]):
  u=tone(k).astype('float32') if k!=1770 else np.column_stack([np.arange(256)]*3)
  v=tone(l).astype('float32')
  pick=np.s_[38:239]
  delta=(v-u)[pick]
  for n in range(k+1,l+1):
   t=hold(n)
   result[l,n]=round(float(unit(((tone(t).astype('float32')-u)[pick]*delta).sum()/(delta**2).sum())),6)
 return result
def paper_plane(img,pad,s,tile):
 # The gate crops the edge of the paper. Extend its pigments before blurring
 # to avoid a spurious band of dark alpha along the top.
 h,w=img.shape[:2]
 f=img.astype('float32')
 f[:,:,:3]*=f[:,:,3:]/255.
 f=c.copyMakeBorder(f,pad,pad+(-(h+2*pad))%s,pad,pad+(-(w+2*pad))%s,c.BORDER_REPLICATE)
 if s>1:f=c.resize(f,(f.shape[1]//s,f.shape[0]//s),interpolation=c.INTER_AREA)
 src=c.GaussianBlur(f,(0,0),max(.36,tile/s-.058))
 src[:,:,:3]*=255./np.maximum(src[:,:,3:],.025)
 return u8(src)
def blink(obj,ref):
 n,x,y,s,*_=obj['keys'][0]
 y+=256.
 img=read(ROOT/obj['file'])
 left,top=584,241
 w,h=228,114
 alpha=c.warpAffine(img[:,:,3],np.float32([[s,0,x-left],[0,s,y-top]]),(w,h),flags=c.INTER_LINEAR)/255.
 g=sigma(n)
 Y,X=np.indices((h,w))
 dx,dy=points(n)
 ox,oy=OFFSET.get(n,(0,0))
 xx=X+left-dx-ox;yy=Y+top-dy-oy
 lids=np.zeros_like(alpha)
 for cx in [650.,735.]:
  path=269.+(.043 if cx<700 else -.04)*(xx-cx)
  dist=((xx-cx)/(35.+g*.3))**2+((yy-path)/(13.+g*.37))**2
  lids=np.maximum(lids,unit((1.68-dist)*1.95))
 mask=np.maximum(alpha,lids)
 pigment=ref[top:top+h,left:left+w]
 col=pigment.astype('float32')
 # Preserve the local ink around the closed lids without spreading it to the hair.
 col+=.08*(col-c.GaussianBlur(col,(5,5),1.3))
 img=rgba(col,mask)
 img[img[:,:,3]==0]=0
 p=save(BAKED/('Awakening'+str(n)+'.png'),img)
 obj['keys']=[[n,left,top-256,1.,1.,0.]]
 obj['file']=p.relative_to(ROOT).as_posix()
def sigma(n):
 return next(r for first,last,r in FOCUS if first<=n<=last)
def develop():
 cfg=json.loads((D/'negative.json').read_text())
 curve=timetable()
 refs=dict(grab(PUPILS,False))
 for obj in cfg['layers']:
  label=obj['name']
  if 'Grade' in label:
   grade=int(label[-4:])
   for k in obj['keys']:
    if (grade,k[0]) in curve:k[4]=curve[grade,k[0]]
   continue
  if 'Lens' not in label:continue
  n=obj['keys'][0][0]
  if n in OFFSET:
   for k in obj['keys']:
    u,v=OFFSET[n]
    k[1]+=u;k[2]+=v
  if label.startswith('PrayerGaze') and n in PUPILS:
   blink(obj,refs[n])
   continue
  if n not in OFFSET:continue
  tex=read(ROOT/obj['file'])
  if 'Paper' in label:
   original=read(ART/(label.split('Lens')[0]+'.png'))
   step=round(obj['keys'][0][3])
   tex=paper_plane(original,ceil(sigma(n)*3.5),step,sigma(n))
  warm=sigma(n)/14.3
  bias=np.float32([.45,1.,1.1])
  if label.startswith('Prayer') and 'Paper' not in label:bias=np.float32([2.,5.2,6.2])
  tex[:,:,:3]=u8((tex[:,:,:3].astype('float32')-82.)*(1.+.033*warm)+82.+bias*warm)
  tex[tex[:,:,3]==0]=0
  p=save(BAKED/(label+'.png'),tex)
  obj['file']=p.relative_to(ROOT).as_posix()
 (D/'illumination.json').write_text(json.dumps(cfg,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':develop()
