"""F299 to the boot dissolve. Ink traces in collar coordinates, held on reference exposure boundaries."""
import json,cv2 as c,numpy as np
from study5 import D,anchor
from pathlib import Path
c.setNumThreads(3)
f=lambda x:np.clip(x,0.,1.)
u8=lambda x:np.round(np.clip(x,0.,255.)).astype('uint8')
# Ink glimpsed through the snow. x,y, drag in x/y, charge and fraction of dry brush.
# A mark is a moment of contact. There are deliberately no closed feet or soles.
glimpses={
 299:[(-18,113,-8,20,.89,.54),(23,106,-6,3,.94,.21)],
 302:[(-21,112,-12,18,.91,.39),(20,107,-2,5,.72,.54)],
 306:[(-20,113,-11,18,1,.14)],
 309:[(-13,116,-11,13,.83,.58),(2,108,-1,6,.99,.28)],
 312:[(6,111,-5,11,1,.17),(13,109,-3,8,.94,.35)],
 315:[(-6,112,-4,11,.89,.41),(21,111,-3,11,.80,.5)],
 319:[(-17,114,-4,13,.94,.21),(24,110,1,10,.91,.49)],
 321:[(-20,111,-5,16,.9,.43),(26,108,-2,5,.96,.36)],
 324:[(-26,117,-13,6,.72,.71),(-1,106,-3,6,.89,.47),(22,109,-2,6,.91,.38)],
 327:[(-18,111,-13,18,1,.15),(12,110,4,8,.95,.46)],
 331:[(-7,112,-12,16,1,.13),(2,112,-3,10,.94,.35)],
 334:[(-3,110,-4,10,.84,.49),(8,107,-3,6,.74,.66)],
 337:[(-8,110,-3,10,.99,.33),(-10,120,1,4,.88,.54),(17,108,1,9,.83,.54)],
 340:[(-18,115,-6,18,1,.12),(23,107,2,6,.94,.27)],
 343:[(-23,113,-9,19,.99,.19),(19,108,2,7,.94,.28)],
 346:[(-24,112,-12,14,.96,.32),(13,110,-2,10,.97,.17)],
 349:[(-16,112,-14,19,.88,.33),(5,112,-1,11,.93,.23)],
 352:[(-6,111,-1,14,.84,.44),(2,112,-5,12,.9,.28)],
 356:[(-18,112,-3,12,.78,.59),(20,110,1,8,.73,.64)],
 359:[(-18,113,-6,12,.55,.56),(14,111,0,4,.48,.55)]}
beats=list(glimpses)
Y,X=np.indices((199,223),dtype='float32')
Y-=46;X-=119
def parts(n):
 rng=np.random.default_rng(23999+n*5)
 def noise(k):return c.resize(rng.standard_normal((199//k,223//k),dtype=np.float32),(223,199),interpolation=c.INTER_CUBIC)
 grain=noise(1);bristle=noise(2);wash=noise(6)
 # Low irregular windblown snow ridge and grey horizontal washes, over the lower edge of the coat.
 grit=noise(4)
 snowY=99+2.4*np.sin(.075*X+n*.62)+.7*grit
 broad=f(1-((Y-snowY)/9)**2-((X-1)/57)**2)
 drift=f(.60+.4*wash+.23*bristle+.12*grain)
 veil=f(broad*1.2)*(.53+.41*drift)
 ink=f(1.-((Y-snowY-2)/3.7)**2-((X-2)/60)**2)*f(.132+.093*wash+.054*bristle+.043*grain)
 def drag(px,py,dx,dy,radius,curve):
  d2=dx*dx+dy*dy
  u=((X-px)*dx+(Y-py)*dy)/d2
  v=((X-px)*dy-(Y-py)*dx)/np.sqrt(d2)-curve*(.5-2*u*u)
  w=radius*(.88-.25*u+.14*grit)+.19*grain
  return f(w+.56-np.abs(v+bristle*.34))*f((.53-np.abs(u))*np.sqrt(d2)+.24)
 for x,y,dx,dy,force,dry in glimpses[n]:
  # Wash in the snow is much lighter than the chips of ink. Omit it on lifted marks.
  if dy>7:
   smudge=drag(x+2,y-11,dx*.7,15,4.6,3.7)
   ink=np.maximum(ink,smudge*f(.128+.058*wash+.069*grain))
  sep=rng.uniform(4.1,6.2) if dy>6 else 4
  for j in (0,1):
   px=x+(j-.5)*sep
   py=y+(.5-j)*rng.uniform(.1,3.5)
   curve=rng.uniform(-2.1,1.6)
   vx=dx+rng.uniform(-1.8,2.2);vy=dy*rng.uniform(.68,1.1)
   w=rng.uniform(.985,1.67)* (1.12 if n in [312,327,331,340,343,346] else 1.)
   a=drag(px,py,vx,vy,w,curve)
   a=np.maximum(a,drag(px-vx*.38,py-vy*.38,1.5+vx*.22,max(1.5,vy*.24),w*1.29,.22))
   # Ink is discontinuous along the shaft. Leave the track between both marks white.
   tooth=noise(1)
   gap=f((grain*.41+tooth*.43+bristle*.38+1.08-1.67*dry)*2.4)
   pressure=f(1.15+.17*grain+.105*wash)
   scratch=drag(px+rng.uniform(-2.7,2.7),py,vx+1,vy*1.45,2.36,curve)
   fleck=scratch*f((tooth-.88)*1.9)*.61
   ink=np.maximum(ink,force*np.maximum(a*gap*pressure,fleck))
  for i in range(3):
   flake=drag(x+rng.normal(0,5),y+rng.normal(0,4),dx*.48-7,dy*.58,.8,1)
   ink=np.maximum(ink,flake*f((grain-1.09)*2)*.68)
 # Distant broken bristles meet the base of the coat in changing directions.
 for i in range(14):
  z=rng.uniform(-40,37)
  a=drag(z,rng.uniform(86,99),rng.uniform(-11,4),rng.uniform(8,19),rng.uniform(.7,1.35),1.2)
  ink=np.maximum(ink,a*f((grain-.72)*2)*rng.uniform(.24,.63))
  veil=np.maximum(veil,a*f((.24-grain)*1.5)*.72)
 alpha=ink+veil*(1-ink)
 color=((222+grain*5)*veil*(1-ink)+(22+grain*11+bristle*7)*ink)/np.maximum(.0001,alpha)
 return u8(np.dstack((color+5,color+1,color-1,255.*alpha)))

# Brushes on shoulder and hem during the last eight poses. Position, angle, length, width, pressure.
winter={
 324:[(32,48,68,31,9,.62)],
 327:[(-16,81,-36,45,8,.64),(22,86,69,35,6,.74)],
 331:[(7,5,49,32,18,.93),(-35,42,28,36,8,.61)],
 334:[(-1,17,-36,38,15,.63),(28,65,66,35,14,.84)],
 337:[(-19,20,-30,26,7,.74),(-49,58,38,20,12,.66)],
 340:[(-18,31,-31,38,7,.73),(-36,61,-32,22,11,.73)],
 343:[(-10,78,-31,37,12,.54),(9,18,42,22,8,.61)],
 346:[(-29,33,38,31,9,.72),(19,30,53,27,11,.99)],
 349:[(-24,23,-48,54,13,.8)],
 352:[(10,6,28,36,16,1),(-9,77,86,43,25,.93)],
 356:[(-9,46,55,40,18,.72)],359:[(28,43,43,40,20,.74)]}
def weather(n,mask):
 rng=np.random.default_rng(145+n)
 def tex(h,w):return c.resize(rng.standard_normal((h,w),dtype=np.float32),(223,199),interpolation=c.INTER_CUBIC)
 rough=tex(69,88)
 grain=tex(199,223)
 a=f(.47*grain+.36*rough-.59)*f(mask*3)*.79
 b=f(.76*grain+.75*rough-1.25)*f(c.GaussianBlur(mask,(0,0),2)*2)*.72
 for x,y,angle,w,h,p in winter[n]:
  t=np.deg2rad(angle)
  u=(X-x)*float(np.cos(t))+(Y-y)*float(np.sin(t))
  v=-(X-x)*float(np.sin(t))+(Y-y)*float(np.cos(t))-.52*h*(u/w)**2
  lines=rng.standard_normal((97,45),dtype=np.float32)
  ink=c.remap(lines,20+u/10,49+.89*v+.24*rough,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
  reach=p*f((1-(u/w)**2-(v/h)**2)*2.5+.17*rough)
  a=np.maximum(a,reach*f((ink+.28+.26*grain)*1.36))
  b=np.maximum(b,reach*f((-ink-.4+.27*grain)*1.6)*.94)
 alpha=f(b+a*(1-b))
 shade=((223+6*grain)*a*(1-b)+(28+10*grain)*b)/np.maximum(.001,alpha)
 margin=f((Y+45)/10)*f((104-Y)/16)
 return u8(np.dstack((shade+4,shade+1,shade,alpha*margin*255)))
def gust():
 # Two fans of dry bristles on the last full pose before the dissolve.
 rng=np.random.default_rng(349)
 h,w=349,552
 g=np.zeros((h,w),np.uint8);cl=np.zeros_like(g)
 def fan(path,spread,count,weight,fade):
  for i in range(count):
   t0=rng.random()*.88
   t=np.linspace(t0,min(1,t0+rng.uniform(.05,.29)),64)[:,None]
   a,b,d,e=np.float32(path)
   mid=(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*d+t**3*e
   drift=rng.uniform(-1,1)
   delta=(1-t)*np.array(spread[:2])+t*np.array(spread[2:])
   pos=mid+drift*delta+rng.normal(0,[.55,.55],mid.shape)
   w0=rng.uniform(.39,1.08)
   if fade:w0*=.44+.44*np.cos(drift*2.)
   pos[:,0]+=rng.uniform(-8,8)*np.sin(t[:,0]*10+drift*2.)
   strength=int(rng.uniform(85,240)*w0*weight)
   dest=g if rng.uniform()>.21 else cl
   for j in range(0,60,5):
    if rng.uniform()<.34:continue
    c.polylines(dest,[np.rint(pos[j:j+7]).astype('int32')],False,strength,rng.choice([1,1,1,1,1,2]).item(),c.LINE_AA)
 fan([(214,197),(293,142),(303,102),(278,19)],(12,12,40,15),282,1,False)
 fan([(268,275),(352,183),(414,139),(364,56)],(35,20,37,32),160,1,True)
 fan([(95,112),(167,50),(246,23),(409,-16)],(41,38,58,17),317,.32,True)
 grain=rng.normal(0,1,(h,w));cloud=c.resize(rng.normal(0,1,(19,27)),(w,h),interpolation=c.INTER_CUBIC)
 ink=f(g/170+.14*grain*(g>0))*f(.92+cloud*.29)
 ink*=f(.99+grain*.21)*np.interp(np.arange(h)[:,None],[0,45,99,153,201,293],[.49,.97,.86,1,.77,.29])
 paper=f(cl/255)*.78
 alpha=ink+paper*(1-ink)
 val=((67+17*cloud+grain*12)*ink+(221+3*grain)*paper*(1-ink))/np.maximum(alpha,.001)
 return u8(np.dstack((val+6,val+1,val-3,255*alpha)))

def build():
 scene=json.loads(Path('v4/scene.json').read_text(encoding='utf-8'))
 old=scene['layers']
 baked=[]
 def put(tag,n,end,z,path,x,y,s=1,a=1):
  if isinstance(path,np.ndarray):
   target=D/f'{tag}_{n}.png'
   if not c.imwrite(str(target),path):raise OSError(target)
   path=target.as_posix()
  baked.append(dict(name='B04_'+tag+'_'+str(n),file=path,z=z,keys=[[i,float(x),float(y),s,a] for i in [n,end]]))
 def pose(name,k):
  ob=next(o for o in old if o['name'].startswith('B04_'+name+'_') and o['keys'][0][0]<=k<=o['keys'][-1][0])
  return ob['file'],ob['keys'][k-ob['keys'][0][0]]
 for n,j in zip(beats,beats[1:]+[362]):
  end=j-1
  k=n if n<=324 else min(n+1,360)
  path,(_,x,y,s,a,*_)=pose('Collar',k)
  if n==337:path='stride/coat_337.png'
  x,y=round(x),round(y)
  x0,y0=anchor(n)
  put('Coat',n,end,14,path,x,y,s,a)
  if n<324:
   file,(_,wx,wy,ws,wa)=pose('Wipe',n)
   rgba=c.imread(file,-1)
   m=f((y0+46+96-wy-np.arange(rgba.shape[0]))/16)
   rgba[:,:,3]=u8(rgba[:,:,3]*m[:,None])
   put('Scuff',n,end,14.085,rgba,round(wx),round(wy),ws,wa)
  else:
   m=c.imread(path,-1)
   mask=c.warpAffine(m[:,:,3],np.array([[s,0,x-x0],[0,s,y-y0]],dtype=np.float32),(223,199))
   put('Scuff',n,end,14.085,weather(n,mask.astype(np.float32)/255),x0,y0)
  put('Footbrush',n,end,14.1,parts(n),x0,y0)
 put('Flurry',349,351,16.84,gust(),958,256)
 for l in old:
  if l['name'].startswith('B04_'):
   # Keep the rig available in v4, end its visible run exactly on the preceding pose.
   l['keys']=[k for k in l['keys'] if k[0]<299]
   if not l['keys']:continue
  if l['name']=='Gust_12':continue
  baked.append(l)
 scene['layers']=baked
 scene['preview']=337
 Path('scene.json').write_text(json.dumps(scene,ensure_ascii=False),encoding='utf-8')
 print('poses',len(beats),'layers',len(baked))
if __name__=='__main__':build()
