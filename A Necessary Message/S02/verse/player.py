from .silk import *
from .grain import dust
from .fire import noisy
from .ember.trace import trace as heat_layer
from Studio.layers import Scene,textures,over,draw
from Studio.silklight import relight
from functools import lru_cache
@lru_cache(None)
def mesh():
 with np.load(D/'cloth.npz') as data:
  t=data['t']
  raw=data['flow'].astype(np.float32)
 # Reject short-lived bends in material space. A fixed screen-space filter
 # would lag the upward scroll and soften the turn of each knot.
 h,w=raw.shape[1:3]
 y,x=np.indices((h,w),dtype=np.float32)
 flow=np.empty_like(raw)
 for i,n in enumerate(t):
  ids=range(max(0,i-9),min(len(t),i+10))
  aligned=[]
  for j in ids:
   dy=(scroll(n)-scroll(t[j]))*h/816
   aligned.append(c.remap(raw[j],x,y+dy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE))
  center=np.median(aligned,axis=0)
  delta=np.clip(aligned-center,-7.,7.)
  weight=np.exp(-.5*((np.array(ids)-i)/4.)**2)
  smoothed=center+np.average(delta,axis=0,weights=weight)
  smoothed=c.GaussianBlur(smoothed,(0,0),1.15)
  flow[i]=39.*np.tanh(smoothed/44.)
 return dict(t=t,flow=flow)

@lru_cache(1)
def pigment(path):
 # Replace white matte contamination with the nearest sound interior dye.
 # Extend RGB beyond the alpha edge so subpixel remapping keeps the same hue.
 atlas=textures.get(path).copy()
 b,g,r,a=c.split(atlas)
 inside=c.distanceTransform((a>128).astype('uint8'),c.DIST_L2,3)
 sound=(inside>4.5)&(b<84)&(c.subtract(r,b)>26)
 _,labels=c.distanceTransformWithLabels((~sound).astype('uint8'),c.DIST_L2,5,labelType=c.DIST_LABEL_PIXEL)
 edge=c.dilate(a,None,iterations=3)>0
 fix=edge&((inside<3.5)|((inside<11)&~sound)|((b>112)&(c.subtract(r,b)<104)))
 atlas[fix,:3]=atlas[sound,:3][labels[fix]-1]
 atlas[:,:,3]=c.GaussianBlur(c.erode(a,None),(3,3),.57)
 return atlas
def deform(n):
 if n>740 and tick[n]==tick[n-1]:n-=1
 u,v=c.split(c.resize(displacement(n,mesh()),(1920,816),interpolation=c.INTER_CUBIC))
 return np.arange(1920,dtype=np.float32)+u,np.arange(816,dtype=np.float32)[:,None]+v+screen(n)
def custom(im,o,p,n):
 if o.get('mesh')!='silk':return False
 u,v=deform(n)
 red=c.remap(pigment(o['file']),u,v,c.INTER_LINEAR)
 relight(red,n-int(tick[n]==tick[n-1]),'verse')
 over(im,red,p[3])
 return True
@lru_cache(None)
def scene():
 return Scene([D/k for k in ('scenery.json','lyrics.json','effects.json','impressions.json','mist.json') if (D/k).exists()],bg=244)
@lru_cache(None)
def heat():
 rng=np.random.default_rng(203)
 return np.load(D/'ignition.npy'),noisy(24,.7,rng)+noisy(6,.33,rng)
def render(n):
 im=scene().render(n,custom)
 im=dust(im,n)
 if 810<n<1097:flurries(im,n)
 return im

@lru_cache(1)
def flakes():
 # A second fall thins out by F920: the source snows hardest while the title
 # burns away and the strands come in.
 return np.hstack([np.random.default_rng(k).uniform(size=(8,320)) for k in (807,808)]).astype(np.float32)

def flurries(im,n):
 t=step(n)
 px,py,u,v,phase,size,cycle,depth=flakes()
 phase=phase*6.283
 # The snow falls down and to the left, 12 to 20 pixels a step, and each flake
 # is drawn out along its path into a faint soft streak of about 6 x 12 pixels
 # (followed in the source over F855-862 and F1044-1047).
 vx=-(6.+6.*u);vy=10.+7.*v
 x=(px*1960+vx*t+9*np.sin(phase+t*.055))%1960-20
 y=(py*856+vy*t)%856-20
 fade=min(1.,(n-810)/20.,(1097-n)/17.)
 alpha=fade*(.28+.40*depth)*unit(2.*np.sin(phase+t*(.034+.044*cycle)))
 alpha[320:]*=float(unit((920-n)/40.))
 speed=np.hypot(vx,vy);ux,uy=vx/speed,vy/speed
 across=1.3+2.0*size**3;along=1.8*across+.5
 d=np.arange(-13,14,dtype=np.float32)
 for j in np.flatnonzero(alpha>.04):
  ix,iy=round(float(x[j])),round(float(y[j]))
  if not (13<=ix<1907 and 13<=iy<803):continue
  # Subpixel centres keep the flakes moving without flicker.
  dx=d+ix-x[j];dy=d[:,None]+iy-y[j]
  r2=((dx*ux[j]+dy*uy[j])/along[j])**2+((dy*ux[j]-dx*uy[j])/across[j])**2
  a=alpha[j]*np.exp(-.5*r2)
  patch=im[iy-13:iy+14,ix-13:ix+14]
  patch[:]=u8(patch+(255.-patch)*a[:,:,None])
def ignite(title,n):
 if n<746:return title
 if n>=845:return render(n)
 verso=render(n)
 if n<865:
  k=float(np.interp(n,[744,811,824,841,865],[.970,.970,.963,.982,1]))
  verso=c.convertScaleAbs(verso,alpha=k)
 a,edge=heat_layer(n,*heat())
 # Preserve darker engraved strokes across the charred area up to the tear.
 k=unit((186.-title[:,:,1].astype(np.float32))/105.)*unit(edge[:,:,3].astype(np.float32)/142.)*(1.-a)
 q=float(unit((n-745)/34.))
 ink=c.LUT(title,u8(np.arange(256)*1.16-35.))
 if n>=746:title=c.blendLinear(ink,title,k*q,1.-k*q)
 # Strokes ahead of the fire darken with the heat, within about 400 pixels of
 # the front. Fitted to the source over F780-828; paper and white type keep their tone.
 front=c.distanceTransform((np.maximum(a,edge[:,:,3]/255.)<.5).astype(np.uint8),c.DIST_L2,5)
 scorch=.33*float(unit((n-765)/24.))*np.exp(-(np.clip(front-60.,0.,2000.)/250.)**1.5)
 stroke=title.astype(np.float32)
 title=u8(stroke*(1.-scorch*unit((200.-stroke[:,:,1])/40.))[...,None])
 im=c.blendLinear(verso,title,a,1.-a)
 over(im,edge)
 return im
def preview(ids):
 group=[]
 for n in ids:
  ref=sample(n)
  out=render(n)
  delta=c.absdiff(ref,out)
  val=round(float(delta.mean()),2)
  print(n,val,flush=True)
  save(R/f'test{n}.jpg',out)
  tile=fit(np.hstack((ref,out)),.279)
  c.putText(tile,f'{n}  {val}',(3,18),0,.47,(225,57,87),2,c.LINE_AA)
  group.append(tile)
  if len(group)==5 or n==ids[-1]:
   save(R/f'card{n}.jpg',np.vstack(group))
   group=[]
if __name__=='__main__':preview(list(map(int,sys.argv[1:])) or [835,849,871,900,945,968,984,1003,1013,1022,1036,1049,1068,1083,1098])
