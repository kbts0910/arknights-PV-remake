"""Six hand-timed diagonal strokes. Pigment and the incoming view have separate channels."""
from Studio.source import *
from Studio.layers import Stack,over,textures
from functools import lru_cache
D=ROOT/'S03'/'cross'
D.mkdir(exist_ok=True,parents=True)
def ease(t,a,b):
 t=unit((t-a)/(b-a));return t*t*(3.-2.*t)
@lru_cache(1)
def base():
 y,x=np.indices((816,1920),dtype='float32')
 u=410+.8660254*x-.5*y
 v=.5*x+.8660254*y
 rng=np.random.default_rng(415)
 def marks(w,h):
  return c.resize(rng.standard_normal((h,w),dtype=np.float32),(1920,816),interpolation=c.INTER_CUBIC)
 def bristle(length,width):
  z=rng.standard_normal((int(1680/width)+3,int(2080/length)+3),dtype=np.float32)
  return c.remap(z,u/length,v/width,c.INTER_CUBIC)
 # Fine hair within clumps in a wide flat brush.
 tooth=1.04*bristle(3.1,1.25)+.37*bristle(19,2.3)+.29*bristle(69,3.45)+.25*bristle(87,14.8)+.68*marks(1920,816)
 shaft=.55*bristle(720,4.5)+.75*bristle(322,18)+.87*bristle(570,74)
 return u+marks(460,201)*3+marks(72,36)*8,v+.84*tooth+2.7*shaft+3.*bristle(422,39),tooth,shaft
def exposure(n):
 if n==1099:n=1098
 u,v,g,k=base()
 def pos(*t):
  return float(np.interp(n,np.array(t)[::2],np.array(t)[1::2]))
 def fan(x,a,b,way=1,soft=25,h1=20,h2=40,strength=.92,mult=1):
  travel=(u-x)*way
  p=ease(travel,-soft,soft)
  p*=ease(v,a-h1,a+h1)*ease(v,b+h2,b-h2)
  p*=unit(.65+ease(travel,0,503)*.5)
  p=unit(p*strength)
  return unit(p+(g*mult+.22*k)*np.sqrt(np.maximum(0,p*(1.-p)))*.76)*ease(p,0,.035)
 a=np.zeros((816,1920),np.float32)
 def union(p):a[:]+=p*(1.-a)
 # First long passing mark and its backstroke.
 union(fan(pos(1098,1203,1100,1008,1101,863,1103,684),1351,pos(1098,1421,1100,1544,1101,1700),1,55,18,86,pos(1098,.32,1100,.64,1101,.95,1104,1.11)))
 if n>=1100:union(fan(1647,1366,1740,1,154,37,15,pos(1100,.33,1101,.67,1103,1.17)))
 if n>=1101:union(fan(pos(1101,1162,1102,1356,1103,1545,1104,1593),1142,1194,-1,29,12,24,pos(1101,.39,1103,.62)))
 if n>=1101:
  union(fan(pos(1101,1910,1102,1601,1103,1250,1104,1067,1105,924,1106,764,1107,491),1040,1485,1,24,37,31,pos(1101,.32,1102,.72,1103,1.12,1105,1.29)))
 if n>=1105:
  end=pos(1105,1117,1106,1396,1107,1597)
  union(fan(end,803,847,-1,19,13,11,pos(1105,.87,1106,.9,1107,1.03)))
  union(fan(end,827,1117,-1,34,56,48,pos(1105,.085,1106,.38,1107,1.32)))
 if n>=1106:
  union(fan(pos(1106,749,1107,255,1109,-184),968,1232,1,49,54,34,1.51))
 if n>=1107:
  union(fan(pos(1107,850,1108,707,1109,544,1110,381,1111,23),185,1143,1,28,23,51,1.74))
  union(fan(pos(1107,1123,1108,1322,1109,1482),478,840,-1,130,39,52,pos(1107,.44,1108,1.07,1109,1.72)))
 if n>=1108:union(fan(1001,-120,151,-1,46,7,12,pos(1108,.21,1109,.95,1110,1.30,1111,1.5)))
 if n>=1109:union(fan(822,98,167,-1,86,18,10,pos(1109,.44,1110,1.36,1111,1.51)))
 if n>=1107:
  a=np.maximum(a,ease(u,1250,1544)*ease(v,800,981))
  a=np.maximum(a,ease(u,1380,1550)*ease(v,1300,1122))
 if n>=1107:
  # Tips lag the broad mark. The pole has already emerged from the black stroke.
  join=ease(u,pos(1107,866,1108,721,1109,552,1110,395)-7,pos(1107,866,1108,721,1109,552,1110,395)+76)
  a=np.maximum(a,join*ease(v,78,204))
  a=np.maximum(a,ease(v,908,985))
  a=np.maximum(a,ease(v,603,717)*ease(u,420,652)*ease(n,1106,1108))
  a=np.maximum(a,ease(v,495,548)*ease(u,319,434)*ease(n,1107,1109))
  if n==1107:a*=1.-.69*ease(v,831,752)*ease(v,429,497)*ease(u,643,425)
  if n==1108:a*=1.-.65*ease(v,835,752)*ease(v,414,495)*ease(u,642,260)
 if n>=1111:a[:]=1
 # Air between the brush hairs catches the previous paper. The stroke pigment
 # is very dark in the lower right, changing to slate grey over the horizon.
 horizon=ease(v,815,1620)
 low=ease(u,1020,349)
 intensity=59.+4.*k+4.3*g-32.*horizon+10.*np.cos((v-1074.)/87.)
 intensity+=22.*np.exp(-((v-1024.)/53.)**2)*ease(u,856,1216)
 intensity-=low*39.*ease(v,625,902)
 l=unit((v-749)/720)
 intensity+=unit((g+k*.08-2.43)*1.8)*157.*(.45+.55*ease(v,963,1142))
 intensity+=unit((g*.69+k*.53-1.9)*1.9)*129.*np.exp(-((v-989.)/72.)**2)
 intensity+=unit((g*.84+k*.72-1.87)*1.72)*134.*np.exp(-((v-355.)/83.)**2)
 intensity-=7.*ease(v,670,336)
 colour=np.dstack((intensity+6.+3*l,intensity+1.,intensity-2.))
 # Uncover the crosses from right to left. Ink trails behind the reveal.
 gap=pos(1098,3741,1104,3020,1106,2460,1108,1810,1110,1635,1111,1515,1113,1116,1115,743,1118,-201,1119,-821)
 wash=ease(v,1202,988)
 tr=ease(u+105*ease(v,1198,1466),gap-9.,gap+50.)
 exposed=pos(1098,0,1104,.03,1105,.14,1106,.29,1107,.49,1109,.52,1112,.74,1115,.84,1119,1.)
 # Keep the top edge light while lower diagonal brushes stay visible.
 pigment=unit((1.-tr)*((1.-wash)*.95+wash*(1.-exposed)))
 pigment*=pos(1098,1.,1110,1.,1115,.82,1118,.37,1119,0.)
 if n<1105:pigment[:]=1.
 else:pigment=np.maximum(pigment,ease(v,589,914)*ease(u,1254,1038)*ease(n,1119,1114)*.82)
 if n>=1105:
  # Two independent reveals. An upright wipe close to the ground; the flag and
  # the blotted seal seen through a thinner upper smear.
  y,x=np.ogrid[:816,:1920]; x=x.astype('float32');y=y.astype('float32')
  tail=pos(1105,2800,1109,2150,1110,1710,1111,1440,1112,1240,1113,1200,1114,1082,1115,981,1116,602,1117,467,1118,88,1119,-676)
  edge=ease(x+y*.04+5.*k+g,tail-83.,tail+70.)
  bottom=ease(v,754.,921.)*ease(y,411.,511.)
  haze=unit((1.-edge)*bottom*pos(1105,1.,1116,.97,1117,.88,1118,.40))
  flag=ease(x,923,995)*ease(x,1222,1091)*ease(y,503,401)
  void=ease(y,571,436)*ease(n,1104.,1108.)
  pigment=pigment*(1.-void*.71)*(1.-bottom)+haze
  pigment*=1.-flag*ease(n,1105.,1107.)*.965
  strokes=np.exp(-((v-1052.)/103.)**2)*ease(u,605.,872.)+np.exp(-((v-372.)/121.)**2)
  pigment=unit(pigment+strokes*ease(n,1105.,1108.)*.68*(1.-edge*bottom)*ease(n,1119.,1113.)*(1.-flag))
  # A weak image of the silk remains inside the damp stroke, then vanishes
  # as the second wipe passes across it. Use only our mesh and its red pigment.
  if 1105<=n<=1116:
   from S02.verse.player import scene,deform
   silk=next(o for o in scene().layers if o.get('mesh')=='silk')
   art=c.remap(textures.get(silk['file']),*deform(min(n,1113)),c.INTER_LINEAR)
   red=art[:,:,3].astype('float32')/255.
   strength=pos(1105,.18,1106,.29,1107,.255,1108,.165,1109,.15,1113,.15,1115,.137,1116,.075)
   trail=ease(x,893,1001)*ease(y,197,327)
   left=ease(x,790,556)*ease(y,628,346)
   top=ease(y,190,67)*ease(n,1109,1107)
   red*=unit(trail+left+top)*(1.-edge*trail)*a*strength
   red*=.92+.08*g;red*=1.-.84*ease(y,498,131)*ease(x,1077,1172)*ease(n,1108,1109)
   # The crossing stripe under the flag is very dark as the paper disappears.
   colour*=1.-(.36*ease(n,1105,1108)*ease(x,984,1024)*ease(y,338,442)*unit(art[:,:,3].astype('float32')/180.))[:,:,None]
   ink=art[:,:,:3].astype('float32')*.52
   weight=unit(pigment*a);w=weight+red*(1.-weight)
   colour=(colour*(weight*(1.-red))[:,:,None]+red[:,:,None]*ink)/np.maximum(w[:,:,None],1.e-4)
   return u8(a*255),u8(np.dstack((colour,255.*w)))
 return u8(a*255),u8(np.dstack((colour,255.*a*pigment)))
def build():
 s=Stack(D,1098,1118)
 for n in range(1098,1119):
  a,ink=exposure(n)
  if n<1111:save(D/f'brush_{n}.png',a)
  s.still('Slate_%04d'%n,ink,200,n,n)
  print(n,a.mean(),ink[:,:,3].mean(),flush=True)
 s.dump()
def render(n,old,now):
 if n<1098:return old
 if n>=1119:return now
 q=now
 if n<=1110:
  a=textures.get(D/f'brush_{n}.png').astype(np.float32)/255.
  # Multiply a single exposed card by the dry-brush reveal.
  q=c.blendLinear(old,now,1-a,a)
 over(q,textures.get(D/f'Slate_{n}.png'))
 return q
def test():
 from S02.verse.paint import scan
 ref=scan()
 rows=[]
 ids=[1098,1100,1101,1102,1103,1104,1105,1106,1107,1108,1109,1110,1111,1113,1116]
 for n in ids:
  # Lightbox test panes only. Production input is rendered by the two artwork stacks.
  a=ref[1097-740].copy();b=ref[1119-740].copy()
  im=render(n,a,b)
  q=fit(np.hstack((ref[n-740],im)),.245)
  c.putText(q,str(n),(11,23),0,.51,(158,199,230),1)
  rows.append(q)
  if len(rows)==5:save(D/f'proof_{n}.jpg',np.vstack(rows));rows=[]
if __name__=='__main__':
 if 'test' not in sys.argv:build()
 test()
