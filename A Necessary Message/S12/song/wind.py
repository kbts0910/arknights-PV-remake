"""Foreground snow passing in front of the raised hand and gold sky."""
from colour import *
def gust_sprite(a,b,theta,sigma,shade,tip=.84):
 x,y=rectmap((0,0,346,274))
 x-=173.;y-=137.
 t=np.deg2rad(theta)
 xp=x*np.cos(t)-y*np.sin(t)
 yp=x*np.sin(t)+y*np.cos(t)
 r=np.sqrt((xp/a)**2+(yp/b)**2)
 core=fade(r,1.23,tip)
 # Air loses contrast before the brightest part of the flake.
 soft0=.88*soft(core,sigma)+.12*soft(core,sigma*2.4)
 return paint(shade,soft0)
def sprites():
 return [
 ('Hand',43.,19.,43.,5.5,[248.,248.,254.],
 [(4417,1255,418,.88),(4423,1252,418,.95),(4460,1234,426,.98),
  (4488,1218,442,1.),(4513,1204,451,1.),(4520,1198,458,.98)]),
 ('Scarf',14.,6.,56.,2.2,[239.,244.,252.],
 [(4417,602,807,.9),(4462,579,829,.95),(4501,557,849,.88),(4520,548,859,.85)]),
 ('Sky',100.,31.,37.,23.,[235.,239.,254.],
 [(4417,861,222,.02),(4426,819,253,.33),(4434,792,278,.68),(4438,770,291,.25),
  (4442,752,302,.34),(4449,710,317,.79),(4457,679,334,.19),(4461,656,346,.33),
  (4470,607,370,.73),(4474,595,374,.89),(4477,587,377,.81),(4480,569,386,.39),(4482,551,398,.03),(4484,533,406,0.)]),
 ('Fan',78.,28.,27.,9.6,[247.,248.,253.],
 [(4450,1527,146,.0),(4456,1542,157,.25),(4466,1573,170,.54),(4474,1581,174,.67),
  (4486,1586,176,.74),(4495,1609,181,.84),(4506,1642,194,.96),(4511,1651,201,.97)]),
 ('Sun',41.,13.,29.,6.,[232.,240.,250.],
 [(4454,1751,192,.18),(4470,1744,194,.54),(4482,1739,198,.83),(4499,1728,204,.81),(4505,1711,216,.69),(4512,1698,227,.48)]),
 ('Iris',18.,7.,29.,3.,[243.,244.,251.],
 [(4464,2622,1227,.0),(4471,2622,1220,.8),(4479,2619,1211,.79),(4492,2616,1197,.16),(4502,2612,1187,.0)])]
def build():
 p=Plan()
 for i,(name,a,b,angle,sigma,tint,schedule) in enumerate(sprites()):
  tag='C.Wind.'+name
  sprite=gust_sprite(a,b,angle,sigma,tint)
  keys=[]
  t,px,py,wt=np.asarray(schedule).T
  for n in range(int(t[0]),int(t[-1])+1):
   x,y,w=(np.interp(freeze(n),t,q) for q in (px,py,wt))
   keys.append(affinekey(n,chain(local('C',n),move(x-173.,y-137.)),w))
  p.place(tag,save(tag,sprite),12.01+i*.018,keys,role='wind')
 p.finish('wind')
if __name__=='__main__':build()
