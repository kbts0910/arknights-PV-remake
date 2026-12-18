"""Materials for the personnel dossiers. No typography is flattened into these maps."""
import numpy as np,cv2
from surface import save,A
rng=np.random.default_rng(17522)
def radiance(x,y):
 x=np.clip(x,0,1);y=np.clip(y,0,1)
 glow=np.exp(-((x+.09)**2+(y-.17)**2)*2.14)
 rgb=(1-y[...,None]**1.72)*np.array([228,227,223])+y[...,None]**1.72*np.array([205,198,189])
 rgb+=((1-(x-.63)**2)*3)[...,None]
 rgb+=(255-rgb)*glow[...,None]*.91
 rgb+=np.clip((.278-x)*480,0,9)[...,None]
 rgb+=np.cos(x*1854-y*806)[...,None]*1.23
 return rgb
def paper():
 h,w=1016,1600
 y,x=np.mgrid[:h,:w].astype('float32')
 y/=h;x/=w
 g=radiance(x,y)
 g+=(255-g)*np.clip(.24-x,0,.14)[...,None]
 g+=rng.normal(0,1,(h,w,1))
 save('opal',g)
 h,w=800,710
 y,x=np.mgrid[:h,:w].astype('float32')
 y/=h;x/=w
 plate=np.empty((h,w,3),'float32')
 plate[:]=[228,235,233]
 def noise(k):
  return cv2.resize(rng.normal(0,1,(k,k)).astype('float32'),(w,h),interpolation=cv2.INTER_CUBIC)
 n4=noise(4);n18=noise(18)
 plate+=(2.4*n4+.65*n18+.31*noise(117)+rng.normal(0,1.1,(h,w)))[...,None]
 plate+=(1-y[...,None])*[5,4,6]
 for i in range(11):
  xm,ym=rng.uniform(0,1,2);theta=rng.uniform(-1.3,2.8)
  d=(x-xm)*np.cos(theta)+(y-ym)*np.sin(theta)+n4*.024+n18*.001
  line=np.exp(-np.abs(d)*rng.integers(50,110))
  plate+=(line*(d>0)*3.8+line*(d<0)*(-1.3))[...,None]
 for pts in [[(0,128),(710,60),(710,63),(0,162)],[(0,331),(380,0),(528,0),(0,417)],[(710,598),(56,218),(710,663)]]:
  mask=np.zeros((h,w),'float32');cv2.fillPoly(mask,[np.array(pts)],1.)
  plate+=mask[...,None]*2.3
 plate+=np.cos(1021*y-136*x)[...,None]*1.42
 save('ice',plate)
def lattice():
 h,w=1080,1440
 y,x=np.mgrid[:h,:w].astype('float32')
 rad=48
 x-=w/2;y-=h/2
 n=np.hypot(x/817,y/700)
 X=x*(1+.042*n);Y=y*(1+.042*n)-x*.027
 def shell(px,py):
  dx=np.abs(np.mod(px+rad*1.5,rad*3)-rad*1.5);dy=np.abs(np.mod(py+rad*.866,rad*1.732)-rad*.866)
  return np.maximum(.866*dx+.5*dy,dy)
 g=np.minimum(shell(X,Y),shell(X+1.5*rad,Y+.866*rad))
 k=np.clip((g-rad*.866+2.65)/1.91,0,1)
 fade=np.clip((x+580)/755,0,1)*np.clip((665-abs(y+28))/290,0,1)*np.clip((810-abs(x-30))/270,0,1)
 rng2=cv2.resize(rng.random((7,9)).astype('float32'),(w,h),interpolation=2)
 img=np.full((h,w,4),255,'uint8');img[...,3]=np.uint8(np.clip(fade*k*(54+105*rng2),0,255))
 cv2.imwrite(str(A/'lattice.png'),img)
def diffuser():
    # Separate rear diffuser, smoked insert and an etched front sheet.
    # Light is strongest at the upper left near a warm fluorescent bank.
    rng=np.random.default_rng(83)
    def field(w,h):
        y,x=np.mgrid[:h,:w].astype('float32')
        return x/w,y/h
    def smooth(a):
        a=np.clip(a,0,1)
        return a*a*(3-2*a)
    def patch(x,y,ox,oy,wx,wy):
        return np.exp(-((x-ox)/wx)**2-((y-oy)/wy)**2)
    def jitter(g,a=.56):
        return g+rng.normal(.5,a,g.shape[:2]+(1,)).astype('float32')
    x,y=field(1440,916)
    k=patch(x,y,.15,.25,.681,.682)
    grey=231+17.8*k-10.7*y**2+3.4*smooth((.5-x)/.46)
    grey-=4.42*patch(x,y,.00,.4,.078,.451)
    back=np.stack([grey+.5+3.2*y**1.5,grey,grey-3.-3.*y],2)
    save('diffuser',jitter(back))
    x,y=field(1228,1024)
    grey=212.8+32.4*patch(x,y,-.077,.168,.85,.587)
    grey+=2.2*patch(x,y,.879,-.013,.357,.228)
    grey-=5.41*patch(x,y,.836,.277,.473,.426)
    grey+=4.32*patch(x,y,.057,.689,.274,.171)
    grey-=14.3*patch(x,y,.52,.972,.494,.263)
    grey-=3.4*y
    shade=smooth((y-.324)/.6)
    hatch=np.cos(x*2*np.pi*104-y*2*np.pi*173.5)
    grey+=hatch*(.53+shade*2.85)*(.776-.623*x)
    cast=1.95*patch(x,y,.914,.413,.348,.51)
    smoke=np.stack([grey+.71+shade*3.63-cast,
                    grey,
                    grey-2.96-shade*4.014+cast*.39],2)
    save('smoke',jitter(smoke,.57))
    # A faint second interference pattern just above the central panel.
    w,h=1216,1080
    x,y=field(w,h)
    def cell(x,y,rad):
        def shell(a,b):
            dx=np.abs(np.mod(a+rad*1.5,rad*3)-rad*1.5)
            dy=np.abs(np.mod(b+rad*.8660254,rad*1.732051)-rad*.8660254)
            return np.maximum(.8660254*dx+.5*dy,dy)
        return np.minimum(shell(x,y),shell(x+1.5*rad,y+.8660254*rad))
    def edge(ox,oy,length,thickness):
        d=cell(x*w-ox,y*h-oy,length)
        return smooth((d-length*.866+thickness*.5+.77)/1.38)
    broad=edge(970,242,58.7,2.76)
    narrow=edge(1008,282,38.55,2.33)
    occlusion=smooth((x-.19)/.44)*smooth((y+.08)/.37)*smooth((1.15-y)/.49)
    shadow=.59+.26*patch(x,y,.64,.27,.45,.19)
    breadth=broad*shadow*occlusion*.144
    areas=(.63*patch(x,y,.87,.433,.216,.219)
            +.38*patch(x,y,.65,.519,.172,.166)
            +.55*patch(x,y,.93,.87,.167,.168))
    rng2=cv2.resize(rng.uniform(.44,1.15,(19,17)).astype('float32'),(w,h),interpolation=2)
    glints=areas*smooth((x-.40)/.25)*rng2*narrow
    img=np.full((h,w,4),255,'uint8')
    img[...,3]=np.uint8(np.clip((breadth+glints*.788)*255,0,255))
    cv2.imwrite(str(A/'silicate.png'),img)

if __name__=='__main__':paper();lattice();diffuser()
