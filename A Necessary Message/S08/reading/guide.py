"""Register paper pigments while omitting moving lettering, both wire knots and glints."""
from palette import *
ids=[3062,3063,3064,3065,3066,3067,3070,3079,3087,3095,3106,3114,3123,3132,3143,3144,3145,3146,3147,3148,3149,3152,3158,3162,3166,3171,3175,3180,3186,3193,3202,3211,3220,3230,3239,3249,3259,3267,3274,3277,3279,3280,3281,3282]
lows=[284,226,206,192,181,172]
def marks(n,im):
 m=gate(n)
 a=wirelift(n)
 g=im[:,:800,1]
 # Suppress wire pressure only near the wire. Preserve negative space.
 f=np.where(m>0,200,0).astype('uint8')
 f[(g>86)&(m>0)]=0
 f=c.dilate(f,np.ones((5,5),'uint8'))
 reject=np.zeros(im.shape[:2],'uint8')
 reject[:,:800]=f
 def rect(x,y,w,h,pad=21):
  c.rectangle(reject,(x-pad,y-pad),(x+w+pad,y+h+pad),255,-1)
 if n<3068:
  rect(lows[n-FIRST],89-a,196,66)
  if n==3067:rect(307,162,364,107)
 elif n<3144:
  rect(0,-a,729,373)
  if n>=3075:rect(86,300,140,249)
  if n>=3083:rect(80,234,477,227)
 else:
  if n>=3151:rect(127,280-a,620+(n==3152)*90,75)
  else:
   rect([419,278,234,207,191,173][n-3144],279-a,121,71)
   if n>=3147:rect(287,279-a,153,71)
  if n>=3163:rect(333,510-a,192,80,31)
  if n>=3175:rect(585,509-a,558+(n<=3186)*192,540,31)
 return reject
def samples():
 val=getdy()
 imgs=[]
 for n,b in frames(ids):
  reject=marks(n,b)
  pos=-val[n-FIRST]-Y0
  reg=slide(b,pos,H)
  bad=slide(reject,pos,H,c.INTER_NEAREST)>0
  bad[:int(np.ceil(pos))]=True
  bad[int(np.floor(pos+815)):]=True
  reg[bad]=255
  imgs.append(reg)
  if n%4==0:print(n,round(pos,2),flush=True)
 return imgs
def crate(pic):
 # The lower two centimetres of the desk are concealed behind the wire
 # knot throughout this shot. Continue the dark vertical with local
 # reflected wood and the lip's existing slanted edge.
 y,x=np.indices((65,62))
 edge=411+.135*y
 source=pic[911:,461:523].copy()
 v=fade(y.astype('float32'),0.,14.)*fade(403+x,edge-2.,edge+1.)*fade(x.astype('float32'),60.,43.)
 q=pic[911:,403:465].copy()
 pic[911:,403:465]=u8(source*v[:,:,None]+q*(1.-v[:,:,None]))
 return pic

def create():
 parts=samples()
 out=[]
 counts=[]
 # Median of registered colours, slightly favouring pigment over pale
 # snowfall. Process strips to restrict simultaneous memory use.
 for a in range(0,H,48):
  p=np.stack([im[a:a+48] for im in parts],axis=-1)
  valid=np.count_nonzero(np.min(p,axis=2)<255,axis=2)
  p.sort(axis=-1)
  target=np.float32(valid-1)*.415
  left=np.maximum(0,np.floor(target)).astype('int32')
  right=np.minimum(len(parts)-1,left+1)
  right=np.where(right>=valid,left,right)
  y,x=np.indices(left.shape)
  l=p[y,x,:,left];r=p[y,x,:,right]
  pick=u8(l+(r.astype('float32')-l)*(target-left)[:,:,None])
  # The warm bokeh passes close to the white rail on the right. Suppress
  # its bright repeated samples, without darkening the clean brush texture.
  low=p[y,x,:,np.maximum(0,np.int32(.12*(valid-1)))]
  diff=pick.astype('float32')-low
  m=fade(blur(diff[:,:,1],2.),5.,16.)*fade(x.astype('float32'),1410,1490)*fade(y.astype('float32')+a,225,290)*fade(y.astype('float32')+a,919,869)
  pick=u8(pick-np.maximum(0,diff-2.25)*m[:,:,None])
  out.append(pick);counts.append(valid)
 pic=np.vstack(out)
 amount=np.vstack(counts)
 active=amount.max(axis=1)>0
 a,b=np.where(active)[0][[0,-1]]
 print(a,b,'unseen',np.count_nonzero(amount[a:b+1]==0))
 pic[:a]=pic[a];pic[b+1:]=pic[b]
 amount[:a]=amount[a];amount[b+1:]=amount[b]
 bad=np.uint8(amount<1)*255
 save(R/'Exclusions.jpg',c.applyColorMap(u8(amount*6),c.COLORMAP_BONE))
 # Remove isolated wire tails at the registration boundary.
 for pts in [[260,55,301,5,308,-9],[371,92,371,110],[271,980,296,959,343,930,340,900],[1591,984,1610,951,1637,940]]:
  c.polylines(bad,[np.int32(pts).reshape(-1,2)],False,255,22)
 save(R/'Vacancies.png',bad)
 pic=c.inpaint(pic,bad,5,c.INPAINT_TELEA)
 save(R/'Guide.png',crate(pic))
 # Retained solely for editing the contour guide, never emitted as a scene layer.
 save(R/'OilStudy.jpg',pic)
if __name__=='__main__':create()
