"""Last, stacked heel, cuffs and straps, dimensioned in millimetres.
+X camera right, +Y direction of travel, +Z up. Origin below heel seat."""
from .study import *
tau=2.*np.pi
class Last:
 def __init__(self,R=False,dense=False):
  self.side=1 if R else -1;self.R=R
  self.count=40 if dense else 20
  self.verts=[];self.cols=[];self.weights=[];self.tris=[];self.parts=[]
  self.heel()
  self.forefoot()
  self.upper()
  self.calf()
  self.P=np.array(self.verts,np.float64);self.T=np.array(self.tris,np.int32)
  self.C=np.array(self.cols,np.float32);self.W=np.array(self.weights,np.float64)
 def add(self,name,data,w,caps=False):
  # Rings start at the back, t=0. Work anticlockwise when seen from above.
  pts,col=data
  n,d=pts.shape[:2]
  j=len(self.verts)
  self.parts.append((name,j,j+n*d))
  self.verts.extend(pts.reshape(-1,3));self.cols.extend(col.reshape(-1,3))
  self.weights.extend(np.array(np.broadcast_to(w,pts.shape[:2])).ravel())
  for r in range(n-1):
   for k in range(d):
    a=j+r*d+k;b=j+r*d+(k+1)%d
    self.tris.extend([(a,b,b+d),(a,b+d,a+d)])
  if caps:
   e=j+(n-1)*d
   self.tris.extend([(j,j+k+1,j+k) for k in range(1,d-1)])
   self.tris.extend([(e,e+k,e+k+1) for k in range(1,d-1)])
 def lathe(self,name,levels,shade,weight,shape=None,caps=False,count=None):
  theta=np.arange(count or self.count,dtype='float64')*(tau/(count or self.count))
  rings=[];col=[]
  for k,entry in enumerate(levels):
   h,y,w,l,*rest=entry
   scale=rest[0] if rest else 1.
   x=w*np.sin(theta);z=np.full(len(theta),h,dtype=np.float64);b=y-l*np.cos(theta)
   if shape is not None:x,b,z=shape(k,x,b,z,theta)
   rgba=shade(k,x,b,z,theta)*scale
   rings.append(np.stack([x,b,z],1));col.append(rgba)
  xyz=np.stack(rings)
  w=weight(xyz[:,:,2]) if callable(weight) else weight
  self.add(name,(xyz,np.stack(col)),w,caps)
 def heel(self):
  def heelcolour(k,x,y,z,t):
   edge=np.power(np.abs(np.sin(t)),7.)
   return np.array([60,42,33])+edge[:,None]*np.array([15,11,9])
  levels=[(0,0,11.2,12,.74),(3,0,12.2,13,.86),(9,0,12,12.5,.93),
          (27,0,12.7,14,.98),(59,1,15,16),(78,2,21,19),(92,3,24,23),
          (101,5,29,27),(109,6,32,32),(112,7,33,32,1.17)]
  def shape(k,x,y,z,t):
   if k<4:
    x=np.sign(x)*np.abs(x/levels[k][2])**.60*levels[k][2]
    y=np.sign(y)*np.abs(y/levels[k][3])**.60*levels[k][3]
   return x,y,z
  self.lathe('01 Heel',levels,heelcolour,0.,shape,True)
 def forefoot(self):
  # Loft the leather shell forward along the instep. Height and width
  # narrow in front of the ankle, then open into the toe box.
  rings=[];col=[]
  T=np.arange(self.count)*tau/self.count
  sections=[(-22,26,96,136),(-12,32,94,152),(5,36,90,161),(20,37,81,157),(40,38,58,149),(59,41,39,148),(74,43,18,119),(87,46,6,103),(107,48,0,88),(127,50,0,73),(149,51,1,59),(166,49,2,51),(181,43,4,45),(193,36,6,39),(200,28,10,30),(202,14,15,25)]
  for i,(y,w,sole,vamp) in enumerate(sections):
   x=np.sign(np.sin(T))*np.abs(np.sin(T))**(.89 if y<59 else .55)*w+self.side*unit((y-92)/84)*(-2.)
   r=np.cos(T)
   height=np.sign(r)*np.power(abs(r),.51 if y<59 else .30)
   z=(sole+vamp)/2-(vamp-sole)/2*height
   if y>=74:
    z=np.where(r>.28,sole+(1.-r)*4.6,z)
    x*=np.where(r>.28,(1.-r*r)**.04/(np.maximum(1.e-3,abs(np.sin(T)))**.345),1.)
    x=np.clip(x,-w,w)
    x*=1.-.067*unit((y-87)/61)*unit((30-z)/24.)
    x*=1.-.076*unit((z-5.)/39.)
    x*=.94+.06*unit((y-73)/24.)
    x[0]=0.
   a=np.stack([x,np.full_like(x,float(y)),z],1)
   a[:,1]-=unit((y-83)/92.)*self.side*x*.051
   b=np.array([59.,43.,34.])+np.abs(np.sin(T))[:,None]*np.array([9.,6.,5.])
   b+=unit((z-7)/144.)[:,None]*np.array([9.,6.,6.])
   if y>75:
    b[r>.52]=[64,49,42]
    b[(r>.40)&(r<=.54)]=[83,61,49]
    b+=np.maximum(0.,np.sin(T*8)*2)[:,None]
   rings.append(a);col.append(b)
  pts=np.stack(rings)
  self.add('02 Vamp and outsole',(pts,np.stack(col)),unit((pts[:,:,2]-105.)/64.)*.37,True)
 def upper(self):
  # Heights referenced to the base of the heel. Two split leaves at the rim.
  def shade(k,x,y,z,t):
   v=unit((z-93.)/164.)
   rim=np.power(abs(np.sin(t)),8.)
   back=np.cos(2*t+1.)
   out=np.array([62,43,34])+v[:,None]*np.array([12,11,9])
   out+=(rim[:,None]**1.6)*np.array([15,13,7])
   out+=back[:,None]*np.array([3.5,2.4,2.])
   out+=unit(.93-abs(np.sin(t+.92))*3.)[:,None]*np.array([5,3,2])
   out+=unit((np.abs(np.sin(t))-.87)*8.)[:,None]*np.array([8,7,3])
   return out
  def bend(z):return unit((z-89.)/78.)
  body=[(82,7,23,22,.86),(89,8,31,32,.91),(97,8,34,38,.98),
        (103,9,35.2,39,1.06),(106,9,35,39,.96),(129,9,37,38),(148,11,37.5,37),
        (172,12,39,39),(192,15,37,37),(216,14,38,36),(232,15,40,39),
        (250,15,43,42),(279,16,49,49),(293,17,52,50,.59)]
  self.lathe('03 Ankle leather',body,shade,bend,None,True)
  def leaf(k,x,y,z,t):
   rise=np.abs(np.sin(t))**12
   h=unit((z-240.)/65.)
   z+=h*(rise*(11.-np.sin(t)*self.side*3.7)-np.cos(t)*8.5)
   return x,y,z-4.5*unit((z-235.)/74.)
  self.lathe('04 Rear cuff',[(192,11,38,39),(201,11,39,39),(251,13,45,43),
    (281,15,53,50),(309,16,63,59),(311,16,64,60,1.17),(312,16,62,59,.68),
    (294,16,54,51,.62)],shade,1.,leaf)
  def leaf2(k,x,y,z,t):
   h=unit((z-287)/28.)
   spike=np.abs(np.sin(t))**8
   z+=h*(spike*33.-np.cos(t)*6.-3.-14.*np.maximum(0.,np.cos(t)))
   x+=h*np.sin(t)*spike*2.2
   return x,y,z
  self.lathe('05 Inner cuff',[(232,14,39,39),(273,16,48,46),(304,16,53,52),
   (313,16,55,56),(315,16,54,56,1.38),(316,16,53,55,.79),(296,18,50,48,.74)],shade,1.,leaf2)
  def quarter(k,x,y,z,t):
   z+=np.exp(-((np.minimum(t,tau-t))/.9)**2)*unit((z-106.)/47.)*42.
   return x*(1.+.052*unit((z-110.)/48.)),y,z+2.
  self.lathe('06 Counter and piping',[(103,6,34,40,.95),(111,6,35,41,1.24),(113,6,36,41,.93),
     (134,7,37,39),(155,9,40,40),(157.3,9,40,40,1.24),(159,9,39,39,1.29)],shade,bend,quarter)
  for j,z in enumerate([151,196]):
   for side in [-1,1]:
    def flap(k,x,y,h,t):
     h+=np.sin(t)*6
     return x+side*37.0,y,h
    self.lathe('07 Side fastening',[(z,6,4,12,.8),(z+2,6,5.,13,1.08),(z+18,6,4.,13),(z+20,6,3.,12,.81)],shade,bend,flap,True,10)
 def calf(self):
  def skin(k,x,y,z,t):
   light=unit((z-302)/45)
   out=np.array([134.,169.,201.])+light[:,None]*np.array([4,4,4])
   out+=np.cos(t+.5)[:,None]*np.array([9,8,7])
   out+=unit((z-395)/115)[:,None]*np.array([17,15,13])
   return out
  self.lathe('08 Calf',[(246,17,23,29,.65),(272,17,24,30,.69),(296,17,25.4,30,.86),
      (309,17,26,31,.98),(350,16,28,32),(399,13,31,35),(470,12,37,39),(536,15,42,44),(636,16,44,45)],skin,1.,None,True)
  def trim(k,x,y,z,t):
   b=unit(1.-1.4*np.cos(t))*7.
   return x,y,z+b+3.*np.sin(2.*t)
  def dye(k,x,y,z,t):
   v=unit(.74+.27*np.cos(t+1.))
   return np.array([66.,47.,36.])+v[:,None]*np.array([14.,12.,10.])
  self.lathe('10 Inner binding',[(286,16,27,32,.78),(299,16,28,33,.84),(309,16,29,35,.89),(312,16,28,34,1.06),(314,16,28,34,1.17)],dye,1.,trim,True)
  if not self.R:return
  for sign in [-1,1]:
   pts=[];cols=[]
   N=96 if self.count>24 else 59
   for z in np.linspace(265.,576.,N):
    p=(z-360.)*sign*np.pi/63.+.336
    levels=[]
    for o in [-7.45,-6.53,0.,6.53,7.45]:
     r=z+o
     a=np.interp(r,[262,309,350,399,470,536],[26,28,30,33,39,44])
     b=np.interp(r,[262,309,350,399,470,536],[34,34,35,38,42,47])
     f=p-o*sign/53.
     levels.append([a*np.sin(f),15.-b*np.cos(f),r])
    pts.append(levels)
    c1=1.+.06*np.sin(p)
    cols.append(np.array([[99.,76.,62.],[77,55,45],[72,52,40],[70,50,39],[63,47,37]])*c1)
   self.add('09 Cross lacing',(np.stack(pts),np.stack(cols)),1.)
@functools.lru_cache(4)
def model(right,dense=False):return Last(right,dense)
if __name__=='__main__':
 for k in (0,1):
  for dense in (False,True):
   a=model(k,dense)
   print(k,dense,a.P.shape,a.T.shape,a.W.min(),a.W.max(),np.min(a.P,0),np.max(a.P,0))
