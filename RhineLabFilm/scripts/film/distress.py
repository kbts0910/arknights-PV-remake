"""Surface maps for the paper negative and ink tanks. All marks are synthesised."""
import numpy as np, cv2
from emulsion import field,save,dest
rng=np.random.default_rng(2578)
def paper():
 w,h=1092,1092
 fb=field(w,h,rng)
 y,x=np.mgrid[:h,:w].astype('float32')
 cuts=fb((158,1),(53,.6),(31,.3),(6,.094),(3,.04),(1,.032))
 # Simulate the brush relief and an iron-oxide negative.
 wrinkled=fb((92,.61),(36,.34),(16,.212),(7,.19),(4,.14),(1,.17))
 surface=cv2.remap(cuts+wrinkled,x+cuts*18+wrinkled*6,y+cuts*15+wrinkled*11,cv2.INTER_LINEAR,borderMode=2)
 oxide=54+surface*38+(x-y)*.072+cv2.Sobel(surface,-1,1,0)*25
 save('oxide',oxide)
 # Dry brush strokes. Work in individual fibre bundles, then raise a few
 # bristles as the ferrule rolls away from the paper.
 def brush(X,Y,endx,endy,rad,pressure=1):
  a=np.zeros_like(x);u,v=endx-X,endy-Y
  n=np.array([-v,u])/np.hypot(u,v)
  for i in range(round(rad*9)):
   t=np.clip(rng.normal(0,.48),-1.12,1.12)
   start=rng.normal(.05+abs(t)*.12,.04);stop=rng.normal(.93-abs(t)*.113,.05)
   knots=np.linspace(start,stop,14)
   pink=rad*t*(1-.291*knots)+rad*.084*np.sin(6.75*knots)+np.cumsum(rng.normal(0,.79,len(knots)))
   pts=np.array([X+u*knots+n[0]*pink,Y+v*knots+n[1]*pink]).T
   cv2.polylines(a,[pts.astype('int32')],False,rng.random()*.32+.65,1)
  a=cv2.GaussianBlur(a,(3,3),.64)
  return np.clip(a*1.35-.14*surface+.088*wrinkled**2,0,1)*pressure*(a>0)
 A=brush(-150,28,900,360,138,.87)
 A+=brush(-169,219,882,403,55,.73)
 A+=brush(-188,548,1034,959,99,.94)
 A+=brush(-39,614,940,1063,61,.47)
 A+=brush(745,-290,1067,1222,153,.87)
 A+=brush(137,-44,367,1235,114,.62)
 A+=brush(123,872,1154,879,63,.84)
 A+=brush(258,695,1085,765,46,.87)
 A+=brush(308,112,1044,182,69,.95)
 grain=fb((17,.28),(6,.33),(2,.42),(1,.54))
 film=np.clip(A,0,1)*(1-(np.abs(grain)+np.abs(wrinkled))*.24)+np.maximum(grain+cuts*.45-1.3,0)
 save('dry',np.clip(film*226,0,238))
def void():
 # Progressive air bubbles and embrittlement of the emulsion.
 w,h=564,980;fb=field(w,h,rng)
 y,x=np.mgrid[:h,:w].astype(np.float32)
 n=fb((217,.35),(78,.38),(27,.34),(14,.26),(4,.24),(2,.69),(1,.74))
 tex=np.zeros_like(n)
 for _ in range(1922):
  x0,y0=rng.uniform(0,w),rng.uniform(0,h)
  rad=rng.pareto(4)*6+.92
  x1,x2=max(0,int(x0-rad-2)),min(w,int(x0+rad+2))
  y1,y2=max(0,int(y0-rad-2)),min(h,int(y0+rad+2))
  select=np.s_[y1:y2,x1:x2]
  X,Y=(x[select]-x0)/rad,(y[select]-y0)/rad
  d=np.hypot(X,Y)
  t=np.exp(-((d-.7)/.19)**2)*(1.-.7*Y-.31*X)*.38+np.exp(-((X-.5)**2+(Y+.16)**2)*6)*1.24
  tex[select]+=t*rng.uniform(.1,1)
 save('foam',tex*254+np.maximum(n-2.2,0)*78)
 w,h=628,360;fb=field(w,h,rng)
 t=fb((82,.51),(23,.41),(9,.44),(5,.61),(1,.85))
 save('salt',np.clip(t*58+62,0,192))
if __name__=='__main__':paper();void()
def etch():
 # The moving carrier leaves vertical runs of concentrated salt. Keep
 # each sequence broken up to suggest a dry, intermittently loaded brush.
 w=h=1152;fb=field(w,h,rng)
 y,x=np.mgrid[:h,:w].astype(np.float32)
 film=np.zeros_like(x)
 def dots(x0,y0,rad,level0):
  x1,x2=max(0,int(x0-rad-2)),min(w,int(x0+rad+2))
  y1,y2=max(0,int(y0-rad*1.5-2)),min(h,int(y0+rad*1.5+2))
  if x1>=x2 or y1>=y2:return
  select=np.s_[y1:y2,x1:x2]
  X,Y=(x[select]-x0)/rad,(y[select]-y0)/rad
  d=np.hypot(X,Y*.76)
  q=np.clip((1-d)*3,0,1)*level0
  film[select]=np.maximum(film[select],q)
 for j in range(178):
  X,Y=rng.uniform([-50,-230],[875,487])
  length=rng.integers(5,44)
  slope=rng.uniform(.078,.211)
  for i in range(length):
   Y+=rng.uniform(3.2,8.7);X+=slope*6.1+rng.normal(0,.73)
   if rng.random()<.34:continue
   dots(X,Y,rng.uniform(.93,3.48),rng.uniform(.24,1))
 for j in range(961):
  X,Y=rng.uniform([-50,632],[254,1209])
  dots(X,Y,rng.uniform(1.1,3.55),rng.uniform(.31,.93))
 press=np.zeros_like(x)
 for k in range(13):
  ys0=rng.choice([135,172,213,246,295,338,375,409,887,932,966])
  amp=rng.uniform(21,85);slope=rng.uniform(-.12,.137)
  startx,stopx=rng.uniform(-48,355),rng.uniform(637,1107)
  for i in range(245):
   e=rng.normal(0,amp*.24)
   X=np.linspace(startx+rng.normal(4,43),stopx+rng.normal(0,49),28)
   Y=ys0+e+X*slope+np.sin(.011*X+k*.27)*6+rng.normal(0,1.46,len(X))
   cv2.polylines(press,[np.column_stack([X,Y]).astype('int32')],False,rng.uniform(.08,.72),1)
 df=fb((99,.33),(41,.18),(11,.21),(6,.18),(3,.23),(2,.24),(1,.41))
 press=np.clip(press*(1+df),0,1)
 save('etching',np.clip((film**.73+press)*(1+df*.28),0,1)*255)
if __name__=='__main__':etch()
