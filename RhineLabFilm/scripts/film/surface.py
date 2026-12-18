"""Parametric paper, scratches and woven film. Material generators only."""
import numpy as np,cv2
from timeline import ROOT
A=ROOT/'assets/film/surfaces'
A.mkdir(exist_ok=True,parents=True)
def save(name,a):
 if a.ndim==3:a=a[...,::-1]
 cv2.imwrite(str(A/(name+'.png')),np.uint8(np.clip(a,0,255)),[16,6])
def folds():
 n=768;y,x=np.mgrid[:n,:n].astype('float32')/n
 rng=np.random.default_rng(11)
 def noise(w,h):
  return cv2.resize(rng.normal(0,1,(h,w)).astype('float32'),(n,n),interpolation=2)
 for i,base in enumerate([(2,6,5),(10,17,15),(38,39,36),(40,45,45)]):
  z=noise(6,7);t=noise(13,12);m=noise(33,26);u=noise(56,65)
  d=np.clip((.32-y)*8,0,1)+np.clip((y-.62)*8,0,1)
  grain=noise(n,n)
  shadow=1+noise(5,6)*.076+grain*.135
  panel=np.ones((n,n,3),'float32')*base*shadow[...,None]
  opacity=np.maximum(0,d*.46+z*.21-u*.037+t*.14)
  panel+=np.maximum(0,(grain*.94+.57)*18*opacity)[...,None]
  for k in range(7):
   a,b=rng.uniform(-.4,1.4,2);theta=rng.uniform(0,np.pi*2)
   r=(x-a)*np.cos(theta)+(y-b)*np.sin(theta)
   h=r-.11*(y-b)**2+.025*z+.002*m+.003*t
   q=np.exp(-np.maximum(0,abs(h)-.001)*rng.uniform(18,223))*np.clip(1.2-u*.086-r*2,0,1)
   panel+=q[...,None]*rng.uniform(4,43)
  lines=[y-.26+.14*x-.014*z,x-.444+.035*np.sin(y*5)+t*.008,y-.764-.036*np.cos(4*x)+z*.022,y-.48+.16*x-z*.012]
  if i==1:lines[1]=y-.477-.108*np.cos(3*x)-.029*t
  for j,k in enumerate(lines):
   w=[.044,.037,.09,.024][j]
   mask=((k>0)&(k<w))*(1-k/w)*np.clip(.53+.24*t+.25*z+.074*m,0,1)
   if j==1:mask*=np.clip(1.5-y*4,0,1)
   mask+=np.exp(-abs(k)*413)*.36
   panel+=(mask*(71+grain*10))[...,None]
  if i>1:
   panel+=noise(5,3)[...,None]*5
   panel+=np.clip(.15-np.abs(y-.655+.06*np.sin(4*x+1)+m*.009),0,.15)[...,None]*188
  # Keep only a very subtle relief on the black stock.
  if i==0:panel*=.44
  if i==1:panel=panel*.74+grain[...,None]*6
  if i>1:panel=panel*.84+4
  save('film'+str(i),panel)
def backgrounds():
 rng=np.random.default_rng(11280);y,x=np.ogrid[:1080,:1920]
 def spot(a,b,w,h):
  return np.exp(-.5*((x-a)/w)**2-.5*((y-b)/h)**2)
 def rgb(c):return np.array(list(bytes.fromhex(c)),'float32')
 for n,base,layers in [
  ('parchment','e8e6e3',[(0,900,468,538,'e1dbd5',.81),(0,100,400,360,'e2dbd7',.65),(1853,985,619,410,'e3dbd9',.87),(970,520,517,358,'edece8',.59)]),
  ('studio','e7e5e1',[(173,327,608,844,'e0dbd5',.68),(956,293,436,500,'f0eee9',.88),(1780,530,666,595,'ebe9e7',.64),(50,960,529,415,'e4e2e0',.69)]),
  ('studioK','e7e5e3',[(124,541,573,708,'d8d6d1',.91),(953,418,358,406,'f8f9f8',.91),(1873,648,540,537,'efebe1',.86)]),
  ('porcelain','edece9',[(128,81,460,398,'e7e4de',.61),(1999,765,853,573,'e8e3dc',.83),(1066,602,535,337,'f2f1ee',.53)])]:
  # Low-frequency light field, no lettering or picture elements baked in.
  c=np.full((1080,1920,3),rgb(base),'float32')
  for a,b,w,h,k,weight in layers:c+=(rgb(k)-c)*(spot(a,b,w,h)*weight).astype('float32')[...,None]
  c+=rng.normal(0,.335,(1080,1920,1)).astype('float32')
  save(n,cv2.resize(c,(960,540),interpolation=cv2.INTER_AREA))
def control_light():
    # Overlapping ceiling strips on the pale wall. They remain stationary
    # when the foreground cutout and department index move past them.
    rng=np.random.default_rng(58118)
    y,x=np.ogrid[:540,:960]
    def step(x):
        t=np.clip(x,0.,1.)
        return t*t*(3-2*t)
    opening=step((x+39)/372.)
    return_light=step((x-706)/137.)
    top=step((583-y)/360.)
    field=np.ones((540,960,3),'float32')*[217.,213.,207.]
    field+=opening[...,None]*[13,14,17]
    field+=return_light[...,None]*[8,7,0]
    field+=top[...,None]*[3.1,4.1,3.2]
    field-=np.exp(-((x-624)/97)**2-((y-288)/193)**2)[...,None]*[1.7,2.1,1.8]
    field+=rng.normal(0,.135,(540,960,1))
    save('studioK',field+.5)
def microfiche():
    # Silvered polyester. Each crease is a ribbon bounded by two
    # independent folds, with a narrow rim on the ridge exposed to light.
    w,h=796,572
    y,x=np.mgrid[:h,:w].astype('float32')
    x/=w;y/=h
    gen=np.random.default_rng(7140)
    def noise(a,b):
        return cv2.resize(gen.normal(0,1,(b,a)).astype('float32'),(w,h),interpolation=2)
    twist=noise(13,9)*.003+noise(38,28)*.0013+noise(131,85)*.00063
    flakes=noise(298,214)
    stock=noise(46,40)*.61+noise(129,111)*.61
    relief=np.zeros_like(x)
    def fold(xs,low,high,level,side=1,fall=.86):
        u=y+twist
        a,b=[np.interp(x,xs,t) for t in (low,high)]
        depth=np.clip((u-a)/np.maximum(.0001,b-a),0.,1.)
        strength=depth if side==1 else (1-depth)
        belt=np.interp(x,xs,level)*(1-fall*(1-strength))*((u>=a)&(u<=b))
        rim=np.exp(-np.abs(u-(b if side==1 else a))/.00184)*np.interp(x,xs,level)
        relief[:]+=belt*(1+.113*stock+.13*flakes)+rim*.58
    fold([.166,.198,.241,.29],[.153,.034,-.02,-.014],[.153,.095,.044,-.012],[0,22,38,9],1)
    fold([.445,.52,.575,.708,.82,.89,.97,1],[-.01,-.03,-.05,.064,.147,.174,.161,.164],[-.01,.052,.094,.154,.202,.221,.233,.234],[10,57,49,42,38,53,25,28],1,.68)
    fold([.555,.625,.68,.764,.829],[-.032,-.02,-.01,.063,.152],[-.032,.035,.036,.098,.152],[7,36,19,11,0],-1)
    fold([.814,.867,.91,.935,1],[-.013,-.015,-.01,-.013,-.002],[-.013,.121,.136,.13,.142],[14,44,32,47,38],1,.48)
    fold([0,.086,.18,.285,.484,.66,.824,.887,.997],[.568,.581,.558,.532,.512,.518,.485,.474,.386],[.615,.631,.658,.671,.671,.655,.569,.523,.386],[33,51,42,52,35,41,32,49,3],1,.87)
    fold([0,.124,.211,.282,.403,.56,.67,.842],[.554,.579,.561,.53,.512,.491,.494,.511],[.597,.592,.574,.552,.532,.53,.523,.511],[11,19,23,21,19,9,7,0],1,.36)
    fold([.848,.927,.983,1],[.513,.45,.417,.391],[.513,.487,.43,.391],[27,47,63,44],1,.28)
    fold([.79,.85,.902,1],[.61,.538,.48,.39],[.61,.596,.558,.398],[3,16,44,11],-1,.57)
    fold([.795,.855,.88],[.904,.522,.461],[.904,.557,.461],[14,28,1],-1)
    fold([.89,.962,.994],[.978,.734,.671],[.978,.774,.671],[5,36,4],-1,.8)
    fold([.081,.236,.323,.361,.415],[1.02,.949,.895,.894,.977],[1.02,1.031,1.029,1.01,.977],[4,13,38,34,0],-1)
    fold([.319,.355,.397],[.894,.911,1.025],[.894,1.021,1.025],[27,45,10],1,.55)
    fold([.326,.407,.482,.527],[.896,.935,.967,.979],[.896,.96,.984,.979],[13,47,35,1],1,.55)
    fold([.365,.44,.501,.58,.639],[.826,.852,.866,.846,1.03],[.826,.91,.972,1.02,1.03],[5,29,51,66,31],-1,.38)
    fold([.439,.482,.511,.603,.644],[.927,.961,.968,.93,1.021],[.927,1.03,1.037,1.03,1.021],[7,21,42,28,4],1,.57)
    # The silver layer fades out toward one corner.
    coverage=np.clip(1.13+.32*(x-.5)-.73*np.exp(-((x-.047)/.28)**2-((y-1)/.191)**2),0,1)
    grain=noise(458,361)*.53+noise(w,h)*.51+noise(218,164)*.55
    floor=1+noise(7,4)*.18
    for name,base,amount,texture in [('film1',[5,13,9],.915,14.35),('film4',[.5,2,1.6],.733,3.65)]:
        p=relief*amount*(1+.35*grain)+texture*grain+.81*stock
        p=np.array(base)*floor[...,None]+p[...,None]
        save(name, np.maximum(p*coverage[...,None],.4))

if __name__=='__main__':folds();backgrounds();control_light();microfiche()
