"""Recover one paint layer with no lamps, letters, figure or sun flares.
The night layer and the beacons have their own keys and do not change the UVs."""
from .masks import *
MASON=A/'stone';MASON.mkdir(exist_ok=True)
def prepare():
 y,x=np.indices((hh,ww),'float32');x+=LEFT;y+=BASE
 high=np.zeros((hh,ww,3),'float32');total=np.zeros((hh,ww),'float32')
 broad=np.zeros_like(high);thick=np.zeros_like(total)
 # Join the low-key engraving to its sunlit detail in the lamp coordinate system.
 support=c.erode((horizon()>245).astype('uint8'),np.ones((6,6),'uint8'))
 for n in [4820,4827,4831,4836,4839,4841,4843,4845,4847,4849,4852,4855,4857,4861,4865,4870,4874,4877]:
  q=stone(frame(n),n).astype('float32')
  mask=stone(clear(n,True).astype('uint8')*255,n)>248
  red=q[:,:,2]-q[:,:,1]
  # Reject a broad zone around each illuminated core.
  sure=(red<49.)&(q[:,:,1]<118.)
  for bx,by in BULBS:sure&=(x-bx)**2+(y-by)**2>42.
  mask=mask&sure&(support>0)
  dark=grid(q,mask,(56,19),.7)
  localmean=c.resize(dark,(ww,hh),interpolation=c.INTER_CUBIC)
  detail=q-localmean
  w=mask.astype('float32')*(.42 if n<4836 else .97 if n<4859 else .68)
  w*=1.-.83*ease(np.abs(detail).max(-1),18.,39.)
  high+=np.clip(detail,-17.,23.)*w[...,None]
  total+=w
  # Cooler, relatively unlit engraving is the colour master. Fill in wide
  # occluded regions in two scales before traversing the face of the walls.
  if 4836<=n<=4845:
   value=q.copy()
   value[:,:,0]=np.clip(value[:,:,0],13.,54.)
   value[:,:,1]=np.clip(value[:,:,1],12.,51.)
   value[:,:,2]=np.minimum(value[:,:,1]+6.,np.clip(value[:,:,2],12.,53.))
   w*=1.-.85*ease(red,4.,31.)
   broad+=value*w[...,None];thick+=w
  if n%5==0:print(n,flush=True)
 fine=spread(high/np.maximum(.01,total[...,None]),unit(total*1.34))
 coarse=grid(broad/np.maximum(.01,thick[...,None]),thick,(56,19),.67)
 layer=c.resize(coarse,(ww,hh),interpolation=c.INTER_CUBIC)
 alter=np.array([3.,2.,2.])*ease(y,508.,818.)[...,None]
 layer+=alter
 # Stitching in occluded areas follows the joint courses on both sides.
 detail=np.clip(fine,-16.,20.)
 joins=np.zeros((hh,ww),'float32')
 for a,b in [(499,5),(568,-4),(578,-3),(718,2),(729,-6),(804,3)]:
  joins+=b*np.exp(-((y-a+.007*x)/2.5)**2)
 for point,shift in [(222,-.111),(454,-.058),(688,-.025),(908,-.005),(1134,.021),(1358,.05),(1587,.081),(1689,.1),(1839,.12)]:
  col=x-(point+shift*(y-532))
  joins+=-8.*np.exp(-(col/9.)**2)+7.*np.exp(-((col+4)/1.4)**2)+2.*np.exp(-((col-6)/1.6)**2)
 detail+=joins[...,None]*(1.-ease(total,.3,2.9))[...,None]
 texture=u8(np.clip(layer+detail*1.17,10.,78.))
 save(MASON/'Silver.png',texture)
 save(S/'plaster.jpg',u8(texture.astype('float32')*4.))
 save(S/'joint.jpg',u8(total*22.))
def install(st):
 im=read(MASON/'Silver.png')
 def track(name,art,z,x,y):
  keys=[]
  for n in range(4811,4884):
   dx,dy,s,angle=transform(wall(actual(n)),x,y)
   keys.append([n,dx,dy,s,1.,angle])
  st.track(name,art,z,keys)
 # An integral underpainting protects the seams when moving the towers.
 for j,(name,polyline) in enumerate([
  ('Wall',None),
  ('West',[(-50,216),(255,216),(248,415),(214,946),(-50,946)]),
  ('East',[(1646,298),(2000,298),(2000,956),(1708,956),(1654,600)]),
  ('Left_gate',[(450,466),(488,433),(476,596),(454,911),(411,911),(449,589)]),
  ('Right_gate',[(1109,462),(1154,463),(1169,942),(1121,942)])]):
  matte=horizon().copy()
  if polyline is not None:
   matte=c.min(c.erode(matte,np.ones((5,5),'uint8')),poly(polyline))
  card,l,t=crop(np.dstack((im,matte)),matte)
  path=save(MASON/(name+'.png'),card)
  track(name,path,6.+j/10.,l+LEFT,t+BASE)
 shadow=np.empty((hh,ww,4),'uint8')
 shadow[:,:,:3]=(10,10,10);shadow[:,:,3]=horizon()
 keys=[]
 for n in range(4811,4863):
  dx,dy,s,an=transform(wall(actual(n)),LEFT,BASE)
  alpha=interp([(4811,.922),(4818,.804),(4824,.686),(4833,.486),(4839,.239),(4845,.121),(4851,0.),(4862,0.)],actual(n))
  keys.append([n,dx,dy,s,alpha,an])
 st.track('Blue_hour',save(MASON/'dusk.png',shadow),7.,keys)
 # Each beacon is a separate small round lamp with its own housing.
 for index,(bx,by) in enumerate(BULBS):
  y,x=np.indices((31,31),'float32');x-=15;y-=15
  halo=.25*np.exp(-.5*((x/5.)**2+(y/3.7)**2))
  core=np.exp(-.5*((x/1.75)**2+(y/2.68)**2))
  if index in (7,10):core*=.81
  spot=u8(255.*unit(core+halo))
  card=rgba(spot,(41,73,216))
  card[:,:,:3]=u8(card[:,:,:3]+core[...,None]*[12.,34.,14.])
  keys=[]
  for n in range(4811,4884):
   dx,dy,s,angle=transform(wall(actual(n)),bx-15,by-15)
   alpha=interp([(4811,0.),(4821,.008),(4827,.022),(4832,.05),(4838,.26),(4845,.49),(4855,.81),(4865,.94),(4874,1.)],actual(n))
   keys.append([n,dx,dy,s,alpha,angle])
  st.track('Lamp_'+str(index+1),save(MASON/f'Lamp_{index+1}.png',card),8.+index*.02,keys)
if __name__=='__main__':
 if 'mount' not in sys.argv:prepare()
 st=Stack(D,4811,4894);install(st);st.dump('masonry.json')
 print(len(st.layers))
