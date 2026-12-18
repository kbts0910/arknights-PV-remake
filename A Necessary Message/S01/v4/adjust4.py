"""Opening snowfield, painted blade and branch paths. Run in S01 with .tools on PYTHONPATH."""
from pathlib import Path
import json,cv2 as cv,numpy as np
P=Path("edge")
base=json.load(open('v3/scene.json',encoding='utf8'))
layers=base['layers']
beats=sorted([(q['keys'][0][0],q['keys'][-1][0]) for q in layers if q['name'].startswith('A02_')])
marks=json.loads(Path('spacing/tree.json').read_text())
def clamp(x):return np.clip(x,0,1)
def u8(x):return np.clip(x,0,255).astype(np.uint8)
def lay(name,n,e,z,img,x,y,s=1,a=1):
 rel=f'edge/{name}_{n:03}.png'
 cv.imwrite(rel,img)
 added.append(dict(name=f'{name}_{n}',file=rel,z=z,keys=[[t,float(x),float(y)+256,float(s),float(a)] for t in [n,e]]))
def motion(n):
 nodes=np.array([(56,1700,126),(65,1678,131),(87,1626,144),(112,1569,156),(121,1550,159),(131,1528,164),(152,1485,178),(174,1438,191),(190,1405,198),(202,1380,205),(215,1358,213),(231,1328,221)])
 return [np.interp(n,nodes[:,0],t) for t in nodes[:,1:].T]
def pressure(n,d):
 # Eleven longitudinal samples of ink weight only, one every eight pixels.
 # The shape of blade, hilt and guard is drawn procedurally.
 if not 81<=n<=165:return np.ones_like(d)
 src=np.load('spacing/%d.npy'%n)[0]
 x,y=motion(n)
 u,v=np.meshgrid(np.arange(-4,5),np.arange(-27,61))
 xx,yy=np.array([[1,-.4],[.4,1]])@np.stack((u.ravel(),v.ravel()))/(1.16**.5)
 paper=cv.remap(src,(xx+x-1340).astype('float32'),(yy+y).astype('float32'),cv.INTER_LINEAR).reshape(v.shape)
 ink=np.min(paper,axis=1).reshape(11,8).mean(axis=1)
 gain=np.clip((222-ink)/96,.085,1.04)
 # A little underlying pigment remains when the snow is at its brightest.
 return .11+.89*np.interp(d,np.arange(11)*8-23.5,gain)
def sword(n):
 # distances in pixels from the centre of the crossguard. Top of hilt at -27, snow line +59.
 rng=np.random.default_rng(340+n)
 X,Y=np.meshgrid(np.arange(118,dtype=float)-77,np.arange(119,dtype=float)-48)
 slope=np.interp(n,[56,112,178,231],[.43,.405,.381,.36])
 off=(X+slope*Y)/(1+slope*slope)**.5
 d=(Y-slope*X)/(1+slope*slope)**.5
 wobble=cv.resize(rng.normal(0,.26,(17,9)),(118,119),interpolation=cv.INTER_CUBIC)
 def band(p,w):return clamp(w+.6-abs(p))
 def length(v,a,b):return clamp(v-a+.45)*clamp(b-v+.5)
 dist=off+wobble
 # independent spine and inked bevel, short crossguard, wrapped grip and pommel
 spine=band(dist,1.87+.003*d)*length(d,0,59.4)
 tint=62+48*clamp((dist+.52)*.88)+19*np.sin(d*.13)
 grip=band(dist,1.67-.002*d)*length(d,-25.8,1)
 guard=band(d-.38-.008*(off**2),1.04)*length(off,-9.4,10.1)
 petal=band(d+.5,2.2)*band(dist,2.9)
 pom=band(dist,1.25)*length(d,-28.6,-24)
 left=band(X+47.+.075*Y+wobble,1.19)*length(Y,-8,41)
 alpha=np.maximum.reduce([spine,grip,guard,petal,pom,left]) 
 pat=rng.normal(0,16,X.shape)
 tone=np.select([guard>.1,petal>.2,grip>.1,pom>.1,left>.1],[107,119,91+14*np.sin(1.87*d),44,133],default=tint)+pat
 # Thin dry gaps follow the observed exposure. Keep an underlying wash even in blown snow.
 broken={65:.22,71:.26,77:.42,81:.26,96:.59,99:.61,106:.42,109:.4,112:.28,124:.44,131:.19,137:.25,140:.56,143:.46,146:.49,149:.72,152:.32,156:.68,162:.44,165:.55,168:.42,177:.5,181:.41,202:.58,206:.38,215:.41}
 strength=broken.get(n,.11)
 loc={96:-8,99:-15,106:-14,109:18,112:24,124:24,140:15,143:0,146:2,149:13,152:-13,156:28,165:36,177:30,181:21,202:-7,215:-10}.get(n,rng.uniform(-15,51))
 wind=np.exp(-((d-loc)/17)**2)
 frag=rng.uniform(0,1,d.shape)
 depth=pressure(n,d)
 alpha*=1-strength*wind*clamp(frag*1.6)*.54-.055*frag
 alpha*=np.where(X<-31,1,depth)
 # Keep the crossguard legible through changing ink pressure. Break up the pigment inside each drawing.
 track=cv.resize(rng.normal(0,1,(24,17)),(118,119),interpolation=cv.INTER_CUBIC)
 coverage=clamp(.91+.15*track+(.24+.08*strength)*rng.normal(0,1,d.shape))
 alpha*=np.maximum(.125,coverage)*(.98 if n in (81,87,90,93,118,121,131,159,174,190) else .91)
 alpha[X<-30]*=clamp(.92+.32*track[X<-30])
 alpha*=1-.14*clamp((d-54)/4)
 alpha[X<-32]*=np.interp(n,[55,72,90,96,103,121,154,165,182,223],[.9,.62,.83,.66,.86,.92,.71,.98,.8,.96])
 # Irregular dry edge, stronger loss of ink across the top of the guard in gusts.
 crumb=cv.resize(rng.normal(0,1,(63,66)),(118,119),interpolation=cv.INTER_CUBIC)
 alpha*=clamp(1.15+.37*crumb+.17*pat/16)
 grain=clamp(.83+.32*crumb-.35*(1-depth))
 alpha[guard>.01]*=grain[guard>.01]
 halo=clamp(1-(abs(dist)/6.4)**2)*length(d,-29,60)
 bits=clamp((rng.random(alpha.shape)-.924)*15)*halo
 alpha=np.maximum(alpha,bits*(.31+.53*(1-depth)))
 tone=np.where(bits>.1,39,tone)
 rgb=np.stack([tone+11,tone+4,tone],axis=-1)
 # Gaussian ink edge integrated in premultiplied space.
 blur=cv.GaussianBlur(alpha,(5,5),.47)
 color=cv.GaussianBlur(alpha[:,:,None]*rgb,(5,5),.47)/np.maximum(blur[:,:,None],.001)
 return np.dstack([u8(color),u8(blur*255)])
def clean():
 # The old mirrored sky strip carries the dark, repeated zigzags. Restore its blank paper only.
 im=cv.imread('ridge/ridge.png',cv.IMREAD_UNCHANGED)
 m=np.zeros(im.shape[:2],np.uint8)
 roi=im[130:365,1680:1980,:3]
 L=cv.cvtColor(roi,cv.COLOR_BGR2GRAY)
 m[130:365,1680:1980]=u8((L<207)*255)
 mask=cv.dilate(m,np.ones((7,7),np.uint8))
 im[:,:,:3]=cv.inpaint(im[:,:,:3],mask,5,cv.INPAINT_NS)
 cv.imwrite('edge/ridge_clear.png',im)
 print('removed ghost pixels',int((mask>0).sum()))
def add_swords():
 clean()
 for n,e in beats:
  x,y=motion(n)
  f=1-.00066*(n-101)
  lay('A02_Hilt',n,e,2,sword(n),x-77*f,y-48*f,f)
def treebank():
 # Register four bark drawings to the same trunk foot in tree space. Keep the ribbon on a separate layer.
 Y,X=np.indices((310,254),dtype='float32')
 sources={}
 for k in (143,152,165,190):
  im=cv.imread(f'edge/t{k}.png')
  measured={143:(95,243),152:(98,247),165:(97,250),190:(91,260)}
  fx,fy=measured[k]
  s=marks[str(k)][2]
  x=(X-37)*s+fx;y=(Y-282)*s+fy
  # extend the tips through the top of the camera aperture
  x+=np.minimum(0,y)*.44
  rgb=cv.remap(im,x,y,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
  lum=cv.cvtColor(rgb,cv.COLOR_BGR2GRAY).astype('float32')
  # reject paper grain outside the trunk; narrow the old thread to its junction
  outside=clamp(((X-37)-.43*(282-Y)-5)/34)
  keep=clamp((X-14)/8)*clamp((290-Y)/5)*clamp((221-X)/14)
  keep*=1-outside*clamp((Y-199)/8)*clamp((X-70)/19)
  keep*=1-clamp((Y-254)/14)*clamp((X-49)/22)
  keep*=clamp((263-X)/31)
  if k==143:keep*=clamp((202-X)/15)
  coverage=clamp((218.-lum)/48)*keep
  sources[k]=(rgb,coverage)
 for i,(n,e) in enumerate(beats):
  rng=np.random.default_rng(n+172)
  k=[143,152,165,152,190,143,152,165,190][i%9]
  if n in (143,152,165,190):k=n
  rgb,a=sources[k]
  # anchor the heel of the trunk while the canopy and ink contour change
  var=cv.resize(rng.normal(0,1,(43,34)).astype('float32'),(254,310),interpolation=cv.INTER_CUBIC)
  xx=X+var*(.26+.50*clamp((214-Y)/152))
  yy=Y+cv.resize(rng.normal(0,.41,(38,21)).astype('float32'),(254,310),interpolation=cv.INTER_CUBIC)
  a=clamp(a*(1.05+.115*var+rng.normal(0,.115,var.shape)))
  layer=cv.remap(np.dstack((rgb,u8(a*255))),xx,yy,cv.INTER_LINEAR)
  x,y,s=marks[str(n)]
  lay('A03_Birch',n,e,3,layer,x-37*s,y-282*s,s)
  if n<96:continue
  # tapered broken thread on the far side of the trunk
  cloth=np.zeros((216,609),np.uint8)
  t=np.linspace(0.,1.,102)
  bend=9*np.sin(t*np.pi*2+i*.56)*t+3.8*np.sin(t*11+i*.25)*t
  tx=(t*297+1)*2
  ty=(6.+83*t+bend+15*np.sin(5*t)*t+4*np.sin(25*t+.4*i)*t)*2
  for j in range(1,len(tx)):
   shade=round(90+100*np.cos(.09*j+i*.41)**2)
   if rng.random()>.19:
    cv.line(cloth,(round(tx[j-1]),round(ty[j-1])),(round(tx[j]),round(ty[j])),shade,1+int(22<j<54 and np.sin(j*.3+i*.57)>.68),cv.LINE_AA)
  val=cv.resize(cloth,(304,108),interpolation=cv.INTER_AREA)
  fr=np.dstack((np.full((108,304,3),[65,61,84],np.uint8),val))
  lay('A03_Thread',n,e,2.95,fr,x+33*s,y-84*s,s,.78)
def build():
 global added
 added=[]
 add_swords()
 treebank()
 # Short, local fans of brush hairs round the hilt. The sword silhouette stays in front.
 for n,e in beats:
  if n not in [81,90,93,109,137,202]:continue
  x,y=motion(n)
  shape=np.zeros((184,180),np.uint8)
  rng=np.random.default_rng(n)
  for i in range(67):
   u=np.arange(38)/37.
   x0=rng.uniform(76,113) if n not in (90,93) else rng.uniform(110,162)
   t0=rng.uniform(0,.48)
   t=t0+u*rng.uniform(.06,.68)
   bend=x0+17*np.sin(t*3.4)-13*t
   v=(13+t*65) if n not in (90,93) else (8+t*148)
   p=np.stack([bend,v],axis=1)+rng.normal(0,.66,(len(t),2))
   cv.polylines(shape,[np.round(p).astype('int32')],False,int(rng.integers(25,132)),1,cv.LINE_AA)
  shape=u8(shape*rng.uniform(.15,1.1,shape.shape))
  lay('A02_Spindrift',n,e,1.94,np.dstack((np.full((184,180,3),[66,61,58],np.uint8),shape)),x-90,y-57,1,.62 if n in [90,93,137] else .95)
 # Remove two phantom blade-shaped streaks in the preceding gesture pass.
 keep=[l for l in layers if not l['name'].startswith(('A02_','A03_','B04_','Dry_Brush_109_','Dry_Brush_206_'))]
 for l in keep:
  if l['name']=='A01_Ridge':l['file']='edge/ridge_clear.png'
  if l['name']=='Dry_Brush_106_04':
   for k in l['keys']:k[4]*=.44
 adjusted=json.loads(Path('bleed/layers.json').read_text())
 for ob in adjusted:
  for k in ob['keys']:
   n=k[0]
   if n>=325:continue
   k[2]+=float(np.interp(n,[222,234,300,325],[0,3.5,3.5,0]))
   if ob['name'].startswith('B04_Wipe_'):k[4]*=.79 if n not in (274,281,315,319) else .92
 base['layers']=keep+added+adjusted
 base['preview']=118
 Path('scene.json').write_text(json.dumps(base,ensure_ascii=False),encoding='utf8')
 print('tracks',len(base['layers']))
if __name__=='__main__':build()
