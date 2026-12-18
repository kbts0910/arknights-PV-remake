"""Two passes of a broken brush across the printed mural.
The first travels up into the type. The second cuts the snow out of it.
The sixteen control spans and secondary bristle marks are independent."""
from .patina import *
WASH=D/'wash'
WASH.mkdir(exist_ok=True)
DARK={
2403:[707,732,745,797,752,763,657,688,616,628,694,698,623,644,678,723,663],
2404:[601,586,710,726,741,697,572,664,598,551,629,664,558,587,595,587,549],
2405:[485,499,566,689,691,650,551,548,498,549,570,583,526,552,571,543,489],
2406:[385,407,411,466,564,562,530,463,441,413,506,464,461,433,409,398,402],
2407:[287,385,390,401,532,494,509,386,411,391,462,428,406,389,374,376,334],
2408:[272,333,341,325,432,437,353,327,357,364,387,389,334,271,289,256,208],
2409:[246,260,296,260,363,369,357,308,308,317,357,319,312,222,264,209,141],
2410:[69,192,216,215,302,319,319,283,277,301,315,251,284,225,145,106,86],
2411:[32,29,79,149,176,291,293,272,261,275,295,235,197,196,131,101,31],
2412:[-93,-51,-63,56,102,205,273,237,247,232,262,210,174,96,46,8,-95],
2413:[-150,-100,-170,-121,-71,0,153,181,181,165,181,134,154,125,-45,-90,-121],
2414:[-150,-153,-136,-157,-126,18,77,91,92,73,59,25,46,-93,-157,-155,-145],
2415:[-185,-180,-185,-175,-139,-107,4,23,15,-40,-46,-128,-137,-190,-210,-195,-181]}
LIGHT={
2406:[1012,1022,932,1040,1030,1002,981,909,647,909,965,980,967,937,938,981,1012],
2407:[963,976,986,972,968,951,839,750,639,688,800,757,746,814,762,769,850],
2408:[580,591,790,801,757,671,651,635,617,644,631,648,577,630,641,631,579],
2409:[510,443,477,604,650,637,616,576,563,584,568,519,497,494,460,424,411],
2410:[343,395,425,483,541,547,507,487,474,484,465,469,446,434,317,266,243],
2411:[127,232,325,356,445,450,420,393,360,384,393,378,371,387,300,224,182],
2412:[115,184,259,279,361,374,363,348,318,348,352,345,332,317,292,204,126],
2413:[68,175,133,191,288,322,331,321,313,305,321,288,276,243,152,11,-76],
2414:[38,46,67,99,148,235,279,298,275,260,267,226,181,87,-31,-130,-180],
2415:[-108,-117,-120,-41,40,65,218,231,213,204,197,143,47,-59,-142,-180,-196],
2416:[-163,-150,-139,-130,-78,-12,57,66,56,47,64,33,-77,-108,-163,-174,-188],
2418:[-220,-200,-192,-190,-190,-121,-2,17,9,11,0,-107,-137,-134,-145,-173,-188]}
def curves(n,keys):
 y=np.array(keys[n],np.float32)
 return PchipInterpolator(np.arange(17)*120.,y)(np.arange(1920)).astype('float32')[None]
def random_field(n,seed):
 # Different scales erode the leading and trailing bristles. The next
 # impression reuses the broader forms and breaks up the finest hairs.
 rng=np.random.default_rng(seed)
 def oct(w,h,g,v):
  return g*c.resize(v.normal(size=(h,w)).astype('float32'),(1920,816),interpolation=c.INTER_CUBIC)
 f=oct(31,11,11.,rng)+oct(144,79,6.5,rng)
 rng=np.random.default_rng(seed+step(n))
 f+=oct(43,35,5.6,rng)+oct(100,161,3.3,rng)+oct(345,391,2.9,rng)
 f+=rng.normal(size=(816,1920)).astype('float32')*1.67
 return f
@functools.lru_cache(1)
def grid():return np.indices((816,1920),np.float32)
def brush(n,bg):
 y,x=grid()
 b,g,r=c.split(sample(n).astype('float32'))
 brightness=g*.6+b*.24+r*.16
 cool=unit((b-r+16.)/17.)
 # Detect the bristle tips in the vicinity of each guide curve.
 # All artist colour and all pixels outside that narrow zone are generated.
 black=interp(n,2403,31.,2405,24.,2407,24.,2409,33.,2410,46.,2411,56.,2414,67.,2418,79.)
 val=unit((black+7.-brightness)/14.)*cool
 if n<=2407:val*=unit((14.-abs(r-b))/10.)
 if n<=2408:val*=unit((12.-abs(b-g))/7.)
 if n<=2415:
  line=curves(n,DARK)
  d=y-line
  w=unit(1.-unit((abs(d)-49.)/86.))
  shake=random_field(n,184)
  # The double-printed boots cannot punch holes in the wash underneath.
  avoid=unit((91.-abs(x-932.))/38.)*ease(n,2403,2413)
  gate=unit((d+shake+2.)/3.7)
  a=gate+(val-gate)*w*(1.-avoid)
  # Restore definite vertical coverage where the edge wave has passed.
  a=np.maximum(a,unit((d+shake*.45-68)/44.))
  if n>=2411:a=np.maximum(a,unit((d-53.)/36.))
  if n<=2404:
   holes=unit((brightness-71.)/68.)*unit((788.-y)/48.)
   a*=1.-holes*unit((94.-d)/36.)
  a=diffused(unit(a),.51)
 else:a=np.ones_like(x)
 if n>=2406:
  y0=curves(n,LIGHT);k=y-y0
  jiggle=random_field(n,498)
  base=unit((k+jiggle+1.)/3.)
  # The sky sweep is white. Exclude pigments of the outgoing illustration.
  sky=c.cvtColor(bg,c.COLOR_BGR2GRAY).astype('float32')
  whiten=unit((brightness-51.)/np.maximum(16.,sky*.56-46.))
  whiten*=unit((69.-abs(g-r))/42.)
  blackband=unit((brightness-68.)/32.)
  whiten=np.maximum(whiten*.83,blackband)
  threshold=np.where(y<86.,49.,53.) if n>=2412 else 45.
  highlight=unit((brightness-threshold-8.)/27.)
  whiten=np.maximum(whiten,highlight*unit((56.-abs(r-g))/21.))
  # The narrow stems on the outer halves precede the sky beneath them.
  if n<=2414:
   twigs=unit((b-g-6.)/12.)*unit((g-r-2.)/8.)*unit((abs(x-960.)-670.)/72.)
   twigs*=unit((g-52.)/28.)*unit((136.-k)/55.)
   whiten=np.maximum(whiten,twigs)
  if n<=2408:whiten*=unit((b-53.)/31.)
  if n<=2415:whiten*=unit((y-curves(n,DARK)-38.)/92.)
  lower=unit((119.-abs(k))/53.)
  avoid=unit((104.-abs(x-952.))/39.)
  mask=base+(whiten-base)*(1.-avoid)*lower
  mask=np.maximum(mask,unit((k+jiggle*.53-80.)/31.))
  mask*=unit((201.+k)/47.)
  if n>=2412:mask=np.maximum(mask,unit((-66.-y0)/71.))
  if n==2418:mask=np.maximum(mask,unit((y-38.)/26.))
  if n==2406:
   xi=np.interp(np.arange(816),[0,591,688,742,816],[934,934,943,955,912])[:,None]
   wid=np.interp(np.arange(816),[0,589,682,740,772,816],[0,0,51,29,12,43])[:,None]
   mask=unit((wid-abs(x-xi)+jiggle*.72)/3.8)*unit((y-592.)/46.)
   mask=np.maximum(mask,unit((whiten-.5)*3.)*unit((106.-abs(x-947.))/49.)*unit((y-575.)/36.))
   mask=diffused(mask.astype('float32'),.51)
  mask=diffused(unit(mask).astype('float32'),.56)
 else:mask=np.zeros_like(x)
 return u8(a*255.),u8(mask*255.)
def under(n,a):
 y,x=grid()
 base=np.array([17.,15.,17.],'float32')
 v=interp(n,2403,1015,2406,824,2407,745,2408,603,2409,494,2410,414,2411,288,2412,220,2413,176,2414,95,2415,31,2416,-29,2418,-92)
 level=unit((y-v+116.)/258.)
 level=ease(level,0.,1.)
 coat=base+level[:,:,None]*np.array([44.,31.,31.])
 # A dimmer second broad stroke is visible in the backing ink.
 band=np.exp(-((y-v+12.)**2)/7229.)*ease(n,2409,2414)
 coat+=band[:,:,None]*np.array([3.,2.,0.])
 coat+=np.sin(y*.043+.83*np.sin(x*.005))[:,:,None]*1.12
 return u8(np.dstack([coat,a]))
def trim(s,name,img,z,n):
 x,y,w,h=c.boundingRect(img[:,:,3])
 if w==0 or h==0:return
 v=img[y:y+h,x:x+w].copy()
 v[v[:,:,3]==0]=0
 s.still(name+'_%d'%n,v,z,n,n+int(step(n)==step(n+1)),x=x,y=y)
def generate():
 s=Stack(WASH,2403,2418)
 sky=Scene([DICE/'layers.json',D/'thorns/layers.json',D/'water/layers.json'])
 for n in range(2403,2419):
  if step(n)==step(n-1):continue
  bg=sky.render(n)
  dark,light=brush(n,bg)
  trim(s,'Night',under(n,dark),26,n)
  if n>=2406:trim(s,'Brush_Ice',np.dstack([bg,light]),37,n)
  print(n,round(dark.mean(),2),round(light.mean(),2),flush=True)
 s.dump()
def preview():
 from Studio.layers import draw,textures
 seq=Scene([WASH/'layers.json',D/'damp/layers.json',D/'sleet/layers.json'])
 def frame(n):
  bg=sample(2402).copy()
  if n>=2405:bg=diffused(bg,interp(n,2405,1.2,2415,11.))
  for o,p in seq.byframe[n]:draw(bg,textures.get(o['file']),p)
  return bg
 contact('turnfirst',list(range(2403,2419)),(0,0,1920,816),.205,4,frame)
 def ink(n):
  bg=sample(2393).copy()
  for o,p in seq.byframe[n]:draw(bg,textures.get(o['file']),p)
  return bg
 contact('inking',list(range(2394,2403)),(565,0,583,756),.49,3,ink)
if __name__=='__main__':generate();preview()
