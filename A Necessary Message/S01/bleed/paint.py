"""A local, registration-neutral drybrush and snow pass. Reference used for coarse pressure only."""
from inspect_clips import *
from pathlib import Path
Y,X=np.indices((212,222),dtype='float32')
f=lambda x:np.clip(x,0.,1.)
up=lambda img:c.resize(img,(222,212),interpolation=c.INTER_CUBIC)
# Local paint centers, direction of dragged bristles, ellipse axes, bend and charge.
events={
234:[(135,58,38,40,20,.32,.85),(62,92,29,38,23,.1,.66)],
237:[(116,71,-38,42,25,.37,.83)],
240:[(128,33,24,33,14,.55,.98),(115,157,14,39,19,.22,.7)],
243:[(66,90,5,32,21,.18,.64)],
246:[(73,120,-39,44,19,-.43,1.03)],
249:[(65,112,-30,29,17,.16,.74)],
252:[(132,146,45,43,18,.13,.91)],
256:[(104,108,66,36,19,.30,1.),(145,56,62,30,14,.23,.66)],
259:[(153,109,47,31,23,-.48,.78)],
262:[(83,75,14,34,15,.39,.85),(142,151,38,41,22,.5,.8)],
265:[(160,136,46,36,17,.33,.89)],
268:[(131,57,65,30,18,.32,.8)],
271:[(151,110,47,44,21,.42,.82)],
274:[(126,34,69,30,15,.15,1.),(157,111,54,44,24,.24,.93)],
277:[(139,64,55,33,21,.51,.95),(75,125,-38,40,20,.16,.95)],
281:[(150,153,37,44,23,.38,.93)],
284:[(85,80,-28,33,14,.39,.9),(133,166,-45,41,19,.24,.86)],
287:[(100,72,37,38,14,.12,.74)],
290:[(160,118,36,53,17,.28,1.),(121,55,-34,30,16,.19,.78)],
294:[(108,124,55,43,18,.5,.95)],
296:[(113,46,31,33,19,.54,1.),(88,167,-69,36,17,.21,.79)],
299:[(67,78,9,25,15,.47,.86)],
302:[(146,105,69,32,16,.25,.73)],
306:[(120,47,63,33,17,.3,.78),(69,114,-52,38,18,-.17,.69)],
309:[(122,68,34,36,18,.19,1.),(69,102,54,25,17,.35,.76)],
312:[(118,83,46,40,17,.16,.77),(101,151,66,39,15,.19,.68)],
315:[(113,75,31,56,28,.13,1.35),(151,128,41,38,14,.16,.9),(60,151,46,43,33,.1,.4)],
319:[(117,57,22,42,34,.47,1.3),(90,111,74,48,19,.2,1.21)],
321:[(67,89,-32,35,15,.4,.78),(122,46,23,27,15,.34,.7)],
324:[(155,121,56,41,14,.36,.76)]}
def field(n):
 layer=next(l for l in layers if l['name']=='B04_Collar_'+str(n))
 _,x,y,s,a,*_=layer['keys'][0]
 left,top=anchor(n)
 m=np.array([[s,0,x-left],[0,s,y-top]])
 im=c.warpAffine(c.imread(layer['file'],-1),m,(222,212))
 return f(im[:,:,3].astype('float32')/255*(222.-im[:,:,1])/178)
def make(n,ref):
 # Downsampled coverage guide controls pigment density, without tracing the source pose.
 g=ref[:,:,1].astype('float32')
 guide=f(up(c.resize(f((221.-g)/141.),(15,14),interpolation=c.INTER_AREA)))
 mask=field(n)
 rng=np.random.default_rng(57*n)
 def noise(step):return up(rng.standard_normal((max(2,212//step),max(2,222//step)),dtype='float32'))
 grain=noise(1)
 wash=noise(9)
 bristle=noise(3)
 def sweep(x,y,angle,w,h,curve,power):
  s=float(np.sin(np.deg2rad(angle)));t=float(np.cos(np.deg2rad(angle)))
  u=((X-x)*t+(Y-y)*s)
  v=((Y-y)*t-(X-x)*s)-h*curve*(u/w)**2
  reach=f((1.-(u/w)**2-(v/h)**2)*2.1+wash*.12)
  # retain broken edges and secondary short marks
  strips=rng.standard_normal((512,72),dtype='float32')
  val=c.remap(strips,32+u/9,256+v*.81+bristle*.15,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
  return reach*power,val*1.15+grain*.28
 pigment=np.zeros_like(X)
 veil=np.zeros_like(X)
 def mark(a,b):
  np.maximum(veil,a,out=veil)
  np.maximum(pigment,b,out=pigment)
 active=f((n-230)/15)*f((327-n)/9)
 for cue in events[n]:
  fog,val=sweep(*cue)
  ink=f((.31-val)*1.25)
  density=f(.115+guide*.78+.18*bristle)
  dry=f((val+.32)*1.36)
  mark(fog*dry*.98,fog*f(density+ink-.84)*1.10)
 # Pale veiling grazes shoulder and windward tips, not uniform reduced opacity.
 local=c.GaussianBlur(mask,(0,0),3.4)
 rag=f(3.1*(local-guide)+.12)
 gate=f((Y-12)/24)*f((172-Y)/28)
 mark(gate*f(.51*grain+.31*bristle+.26*wash+.56*rag-.59)*f((mask+.34)*1.2),gate*f((guide-.069)*3.5)*f(guide-local+.33)*f(.82*grain+.68*bristle-.29))
 # Scallop the fringe with short strokes pointing down and left.
 for i in range(11):
  xx=87+5.9*i+rng.uniform(-2,3)
  yy=139+rng.uniform(-8,5)
  fog,val=sweep(xx,yy,106-(xx-95)*.55+rng.uniform(-18,18),11+rng.uniform(-3,6),1.8,.34,.94)
  mark(fog*f(.52*grain+.14),fog*f(.85+.73*val)*f(.23+guide))
 # Interrupted snow band: occlude leg tops, allow fleeting brush flecks and partial toe prints.
 snowY=163+3*np.sin(X*.045+n*.31)+1.8*bristle
 bed=f(1.-((Y-snowY)/11)**2-((X-123)/54)**2)
 feet=f(1.-((Y-178)/19)**2-((X-123)/54)**2)
 step=np.interp(n,[234,240,249,256,262,269,274,284,299,312,321,324],[.96,.9,.7,.47,.92,.54,.86,.98,.78,.73,.91,.51])
 opacity=f(.02+step*.28+bristle*.34+wash*.24+grain*.44)
 mark(f(bed*1.29)+feet*opacity,feet*f(.8*grain+.52*bristle-.52)*.65*f(guide*3.5+.12))
 for xx in (104,141):
  fog,val=sweep(xx+rng.uniform(-8,8),173,-52+rng.uniform(-21,21),19,11,.3,.84)
  mark(fog*f(.44+val)*.83,fog*f(-.84-val)*.64)
 # Tiny broken ink strokes follow the articulated heels, not the screen.
 for side in ('Near','Far'):
  heel=next(l for l in layers if l['name']=='B04_'+side+'_heel')
  _,px,py,sc,amp,angle=next(k for k in heel['keys'] if k[0]==n)
  theta=np.deg2rad(angle)
  x0=px-anchor(n)[0]+sc*(70*np.cos(theta)+24*np.sin(theta))
  y0=py-anchor(n)[1]+sc*(24*np.cos(theta)-70*np.sin(theta))
  for j in range(3):
   a1=rng.uniform(-6,5)+x0
   b1=y0-rng.uniform(2,8)
   fog,val=sweep(float(a1),float(b1),103-angle+rng.uniform(-19,14),rng.uniform(4,9),rng.uniform(1.2,2.4),.46,1)
   marks=fog*f(.76+val*.87+grain*.41)*f(.58+guide*1.6)
   mark(fog*f(-val-.33),marks*amp)
 # Mix physically separate pigment and snow coverage into a transparent pass.
 a=f(veil)
 b=f(pigment)
 m=b+a*(1-b)
 color=((224+grain*5)*a*(1-b)+(31+19*grain)*b)/np.maximum(.00001,m)
 col=np.dstack((color+3,color,color-2,m*(active*.74+.26)*255))
 marg=f(np.minimum.reduce([X,Y,221-X,211-Y])/14.);col[:,:,3]*=marg
 col[m<.01]=0
 return np.clip(col,0,255).astype('uint8')
def blend(prev,img):
 a=img[:,:,3:4].astype('float32')/255
 return (prev*(1.-a)+img[:,:,:3]*a+.5).astype('uint8')
def stat(buf):
 for j in range(3):
  a=buf[:,j,:,:,1].astype('float32')
  for b in [a[:,22:141,42:177],a[:,141:162,83:169],a[:,162:192,88:169],a[:,170:184,91:146]]:
   print(j,round(float((b<120).mean()),3),round(float((b<63).mean()),3),round(float(b.mean()),1),round(float(np.abs(np.diff(b,axis=2)).mean()),2))
def go():
 buf=np.load(D/'study.npz')['buf']
 results=[]
 for i,n in enumerate(times):
  ref,prev=buf[i]
  img=make(n,ref)
  filename='bleed/wipe_%03d.png'%n
  c.imwrite(filename,img)
  results.append([ref,prev,blend(prev,img)])
  x,y=anchor(n)
  end=times[i+1]-1 if i+1<len(times) else 324
  keys=[[t,int(x),int(y),1,1] for t in sorted(set([n,end]))]
  layers.append(dict(name='B04_Wipe_%03d'%n,file=filename,z=14.085,keys=keys))
 (D/'layers.json').write_text(json.dumps(layers))
 result=np.array(results)
 stat(result)
 sheet(result[:,[0,2]],'result')
if __name__=='__main__':go()
