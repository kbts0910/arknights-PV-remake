"""Calibrate the passing glow and reconstruct the earlier side of the pan."""
from expect import response,NODES
from mast import *
from bronze import palace
SETTINGS=D/'dissolve.json'
def knobs():return json.loads(SETTINGS.read_text(encoding='utf8'))
def lookup(n):
 c=knobs()
 if n<B0:return c['nearFade'][n-A1-1]
 return c['lampFade'][n-B1-1]
def sample_image(a,m,stride):
 return c.resize(a,(m.shape[1]//stride,m.shape[0]//stride),interpolation=c.INTER_AREA)
def diffuse(src,confidence,sigma=(27.,10.,4.,1.),stride=8):
 # Normalised coloured diffusion from only supported canvas cells.
 # This buries the previous shot's relief and all small lights.
 confidence=confidence.astype('float32')
 w=sample_image(confidence,confidence,stride)
 p=sample_image(src.astype('float32')*confidence[:,:,None],confidence,stride)
 field=np.zeros_like(p)
 global_colour=p.sum(axis=(0,1))/max(.001,w.sum())
 field[:]=global_colour
 for radius in sigma:
  m=blur(w,radius)
  d=blur(p,radius)/np.maximum(m,.001)[:,:,None]
  a=fade(m,.008,.16)[:,:,None]
  field=field*(1-a)+d*a
 return u8(c.resize(field,(src.shape[1],src.shape[0]),interpolation=c.INTER_CUBIC))
def latent(a,z,rate,curve):
 m=curve
 table=response(m)
 k=np.arange(3)
 alpha=rate
 first=table[a,k]
 second=table[z,k]
 val=first+(second-first)/alpha
 return u8(np.dstack([np.interp(val[:,:,k],row,NODES) for k,row in enumerate(m)]))
def recover(rig,n,sc,ref):
 data=knobs()
 alpha=lookup(n)
 far=sc.render(n)
 raw=latent(far,ref,alpha,data['linearise'])
 # The new wall is already out of focus. Use that fact to reject
 # residual contrast from the old wall, sharp wrist and glowing eyes.
 bronze=rig.bronze(n)
 curb=rig.curb(n)
 steel=blur(c.dilate(bronze,np.ones((17,17),'uint8')),6.)
 top=blur(c.dilate(curb,np.ones((31,31),'uint8'))-c.erode(curb,np.ones((21,21),'uint8')),5.)
 distant=c.cvtColor(far,c.COLOR_BGR2GRAY)
 detail=c.absdiff(distant,blur(distant,6.))
 f=fade(c.dilate(detail,np.ones((15,15),'uint8')).astype('float32'),23.,3.)
 conf=(1.-top)*(1.-steel*.97)*(.014+.986*f)
 conf[steel>.62]*=.2
 coarseness=1.-alpha
 seed=diffuse(raw,conf,(15.,7.,2.7,1.+coarseness*.4),8)
 clean=c.medianBlur(fit(raw,.25),5)
 clean=c.resize(clean,(1920,816),interpolation=c.INTER_CUBIC)
 t=(.4+.56*alpha)*blur(conf,4.)[:,:,None]
 merged=u8(t*clean+(1.-t)*seed)
 # Deep shadows at the wall foot are much less affected by the old
 # crimson response than the upper sky. Preserve their neutral darkness.
 return fit(merged,.25),fit(conf,.25)

LIGHT={4081:(1645,673),4082:(1520,695),4083:(1396,718),4084:(1276,740),4085:(1163,763),
       4086:(1053,786),4087:(936,807),4088:(824,831),4089:(706,851),4090:(591,876),4091:(477,901)}
PILLAR={4081:(730,236),4082:(628,249),4083:(523,264),4084:(436,282),4085:(342,303),4086:(245,319),
        4087:(157,345),4088:(72,365),4089:(-30,389),4090:(-124,416),4091:(-215,444)}
def reproject(n,k):
 # Weighted piecewise motion. Low parts of the front rank centre on
 # the passing lamp. Upper masonry tracks the nearest two roof anchors.
 yy,xx=np.indices((204,480),dtype='float32')
 x,y=xx*4+1.5,yy*4+1.5
 u,v=position('Keep',n),position('Keep',k)
 b,e=position('Bastion',n),position('Bastion',k)
 advance=v[:2]-u[:2]
 side=e[:2]-b[:2]
 t=fade(x,u[0],b[0])
 dx=advance[0]+t*(side[0]-advance[0])
 dy=advance[1]+t*(side[1]-advance[1])
 pole=np.float32(PILLAR[k])-np.float32(PILLAR[n])
 walk=np.float32(LIGHT[k])-np.float32(LIGHT[n])
 gaze=fade(np.abs(x-PILLAR[n][0]),325.,125.)*fade(y,PILLAR[n][1]-92.,PILLAR[n][1]+60.)
 cross=fade(y,LIGHT[n][1]-430.,LIGHT[n][1]-230.)*fade(x,PILLAR[n][0]+190.,LIGHT[n][0]-90.)
 dx=(dx*(1.-gaze)+pole[0]*gaze)*(1.-cross)+walk[0]*cross
 dy=(dy*(1.-gaze)+pole[1]*gaze)*(1.-cross)+walk[1]*cross
 return xx+dx*.25,yy+dy*.25
def registered(dataset,n):
 # Average the same surface at several instants to recover colour behind
 # the first statue. No frame is used as a background picture.
 x=np.arange(480,dtype='float32')[None,:]
 cels=[];mass=[]
 for k,(source,confidence) in dataset.items():
  u,v=reproject(n,k)
  p=c.remap(source,u,v,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
  valid=c.remap(confidence,u,v,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
  base=lookup(k) if k<C0 else 1.
  distance=abs(n-k)
  weight=valid*base**2.7/(1.+(distance/3.2)**2)
  if k==n:weight+=.012+valid*base**4*2.
  else:weight*=fade(np.minimum(u,479.-u),0.,34.)
  cels.append(p);mass.append(weight)
 stack=np.stack(cels).astype('float32')
 w=np.stack(mass)
 weight=w.sum(axis=0)
 first=(stack*w[:,:,:,None]).sum(axis=0)/np.maximum(.001,weight)[:,:,None]
 for _ in range(2):
  gate=1./(1.+np.mean(np.abs(stack-first[None]),axis=3)**2/21.**2)
  pressed=w*gate
  first=(stack*pressed[:,:,:,None]).sum(axis=0)/np.maximum(.00001,pressed.sum(axis=0))[:,:,None]
 # The grain in dim regions is intentionally smoother than the silhouettes.
 d=fade(weight,.2,.01)[:,:,None]
 smoothed=(1.-d)*first+d*blur(first,3.5)
 return c.resize(u8(smoothed),(1920,816),interpolation=c.INTER_CUBIC)
def paintings(subset=None):
 ids=[n for n in TICKS if subset is None or n in subset]
 if min(ids)<C0:
  rig=Rig(1);sc=palace(1)
  data={}
  for n,q in frames(range(B1+1,4092)):
   if n<C0:data[n]=recover(rig,n,sc,q)
   else:data[n]=(fit(q,.25),np.ones((204,480),'float32'))
  for n in ids:
   if n<C0:yield n,n,registered(data,n)
 ids=[n for n in ids if n>=C0]
 if ids:
  for n,q in frames(ids):yield n,n+int(n+1 in HOLDS),q
def survey():
 pages=[];sky=[]
 for n,end,img in paintings(range(4081,4089)):
  q=img.copy();pages.append(fit(q,.37))
  for name,pts in walls(n):c.polylines(q,[np.int32(np.rint(pts))],True,(140,186,66),2,c.LINE_AA)
  sky.append(fit(q,.37))
 for title,rows in [('Passage',pages),('FirstShapes',sky)]:
  save(R/(title+'.jpg'),np.vstack([np.hstack(rows[j:j+2]) for j in range(0,8,2)]))
if __name__=='__main__':survey()
