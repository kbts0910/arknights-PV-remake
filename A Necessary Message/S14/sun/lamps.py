"""Light sources in the mountains. The flickering red window has an
independent cadence. The visible vertical flare in the first eight frames
sits in front of the unlit landscape."""
from .meters import *
FX=D/'optics'
FX.mkdir(exist_ok=True)
def flare_curve():
 rows=[];samples=[]
 cy,cx=np.indices((128,108),dtype='float32')
 cy-=64;cx-=54
 for n in range(4909,END):
  x0,y0=beacon(n)
  x0+=np.interp(n,[4909,4925,4956,4970,5000,5040,5081,5113],[5,3,1.,0.,1.,3.,5.4,7.7])
  y0+=np.interp(n,[4909,4931,4960,4990,5044,5113],[10.,6.,2.,0.,-.5,0.])
  q=c.remap(frame(n),cx+float(x0),cy+float(y0),c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101).astype('float32')
  red=q[:,:,2]-.41*q[:,:,0]
  side=(np.median(red[:,18:31],axis=1)+np.median(red[:,77:89],axis=1))*.5
  power=red-side[:,None]
  a=c.GaussianBlur(power,(5,5),1.44)
  w=unit((a-15.)/81.)*ease(abs(cx),24.,17.)*ease(abs(cy),39.,21.)*(cy+y0>=0)
  dx=(w*cx).sum()/(w.sum()+25.)
  dy=(w*cy).sum()/(w.sum()+75.)
  centre=np.abs(cx-dx)<8
  core=np.abs(cy-dy)<6
  m=np.median(a[core&centre])
  rows.append([n,x0,y0,dx,dy,m])
  if n>=4912 and m>69.:
   samples.append(u8(np.clip(power/m,0.,1.)*255.))
 raw=np.array(rows)
 # The emissive core wobbles inside the rock cutout. Filter measurement noise
 # while retaining the pulse on every frame, even on brightness holds.
 out=raw.copy()
 out[:,1]+=gaussian_filter1d(raw[:,3],2.75)
 out[:,2]+=gaussian_filter1d(raw[:,4],4.3)
 out[:,5]=np.clip((out[:,5]-1.)/151.,.009,1.12)
 np.savetxt(D/'beacon.csv',out[:,[0,1,2,5]],fmt='%.6f',delimiter=',',header='frame,u,v,power')
 save(S/'ember_avg.jpg',u8(np.median(samples,axis=0)))
 print('Lamp',np.percentile(out[:,5],[0,10,50,90,100]),flush=True)
def tintmask(rgb,mask):
 return np.dstack([u8(np.broadcast_to(np.float32(rgb),(*mask.shape,3))),u8(255.*unit(mask))])
def window(st):
 t=np.loadtxt(D/'beacon.csv',delimiter=',')
 y,x=np.indices((124,90),dtype='float32')
 y-=62.;x-=45.
 a=ease(abs(x-.016*y),18.7,11.)*np.exp(-.5*(abs(y/16.1)**2.1))
 a*=1.-.16*ease(y,7.,11.)-.19*ease(y,14.,28.)
 b=np.exp(-.5*((x/20.)**2+(y/23.)**2))
 fine=.95-.11*np.sin(x/4.+y/6.)*.3-.22*np.exp(-.5*((y+.28*x+10.)/1.81)**2)
 for i,(name,mask,rgb) in enumerate([('EmberHalo',.137*b,[98,136,236]),('RedWindow',a*fine*.958,[68.,94.,215.])]):
  im=tintmask(rgb,mask)
  keys=[]
  for n,u,v,k in t:
   s=np.interp(n,[4909,4951,5015,5113],[.978,.994,1.027,1.058])
   keys.append([int(n),u-45.*s,v-62.*s,s,min(k,1.),0.])
  st.track(name,save(FX/(name+'.png'),im),6.0+i*.01,keys,unit='ember')
def opening(st):
 # Early fade from the end colour of the golden gate. A real animated dark
 # filter attenuates the figure and the two moving threads identically.
 q=np.full((816,1920,3),8,'uint8')
 st.track('FadeFromNight',save(FX/'Night.png',q),8.1,[[n,0,0,1.,1.-exposure(n),0] for n in range(START,4913)])
 for n,k in enumerate([.067,.323,.43,.461,.434,.388,.24,.047],4902):
  v,u=np.indices((492,176),dtype='float32')
  u-=88.
  # Pair a slightly green cyan outer flare with a narrow amber streak.
  # Both halves are aligned with the projected centre of the solar disc.
  sigma=np.interp(v,[0,39,160,390],[8.,10.,15.,28.])
  tau=np.interp(n,[4902,4903,4904,4905,4906,4907,4908],[168.,171.,122.,91.,67.,44.,36.])
  slope=np.exp(-v/tau)*ease(v,492.,323.)
  b=np.exp(-.5*(u/(2.4*sigma))**2)*slope*k*.34
  a=np.exp(-.5*(u/sigma)**2)*slope*k*.86
  sx,sy=sr(n)
  for j,(name,mask,col) in enumerate([('Shaft',b,[137.,221.,239.]),('Core',a,[67.,166.,219.])]):
   tag=f'{name}_{n}'
   st.still(tag,save(FX/(tag+'.png'),tintmask(col,mask)),8.23+j*.02,n,n,sx-88.,0.,unit='shaft')
def sparkle(st):
 # The early soft white core blooms vertically before the lens clears the
 # rocks. This outer lobe is only visible for the first few bright exposures.
 v,u=np.indices((260,232),dtype='float32')
 u-=116;v-=130
 rad=np.hypot(u/32.,v/47.)
 d=np.exp(-.5*rad*rad)*ease(rad,2.8,1.6)
 keys=[]
 for n in range(4903,4917):
  x,y=sr(n)
  k=np.interp(n,[4903,4907,4909,4911,4913,4916],[.09,.50,.51,.27,.1,0.])
  keys.append([n,x-116.,y-130.,1.,k,0.])
 st.track('Emergence',save(FX/'Emergence.png',tintmask([148.,206.,245.],d)),8.27,keys,unit='shaft')
def compile():
 st=Stack(D,START,END-1)
 window(st);opening(st);sparkle(st)
 st.dump('lamps.json')
if __name__=='__main__':
 if 'mount' not in sys.argv:flare_curve()
 compile()
