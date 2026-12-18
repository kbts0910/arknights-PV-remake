"""The change of viewpoint is painted on three holds. Ice is lifted to
white in an expanding oval between the two positions of the walker."""
from .slope import *
def blizzard(st,n,t,a,y,g):
 # White mist pulse between the high shot and the lower reverse angle.
 mask=np.exp(-.5*(((X-1330.)/630.)**2+((Y-196.)/351.)**2))
 p=unit(mask*1.33)*unit((X-127.)/481.)*y
 im=np.full((560,1920,4),255,'uint8')
 im[:,:,3]=u8(255.*p)
 keys=[[i,0,0,1.,float(v),0.] for i,v in zip(range(n,t),a)]
 st.track(f'M00_Blaze_{n}',im,g,keys)
def torn(st,n,t,src,salt):
 # Porous granulation on the foreground, before the type and live figure.
 p=src[:,:,1].astype('float32')
 outline=unit((1540.-X)/221.)*unit((Y+366.-X*.29)/115.)
 if n==224:
  gap=unit((np.hypot(X-1016.,Y-225.)-79.)/18.)
  tree=unit((np.hypot((X-488.)*1.25,Y-149.)-146.)/25.)
  outline*=gap*tree
  outline*=unit((1180.-X+Y*.49)/251.)
 # Measure the paper's white point in the film. Light and soot belong to
 # separate passes so the lift does not affect the figure or the hilt.
 p=np.clip((p-255.*.09)/.91,0.,255.)
 ink=np.minimum(.98,unit((248.-p)/(248.-49.)))
 pressure=ink*outline
 dark=49.+salt*1.7
 grain=c.merge((dark+23.,dark,dark-14.))
 stock=np.empty((560,1920,4),np.uint8)
 stock[:,:,:3]=247
 stock[:,:,3]=u8(247.*outline)
 crop(st,f'M01_Light_{n}',stock,1.81,n,t)
 v=unit(.5+(Y-295.-.064*X)/62.)
 for j,(lab,w) in enumerate([('Bank',1-v),('Slope',v)]):
  alpha=1.-np.power(1.-pressure,w)
  crop(st,f'M02_{lab}_{n}',u8(np.dstack((grain,alpha*255.))),1.82+.01*j,n,t)
def build():
 st=Stack(E,218,234,256,(1920,560))
 rng=np.random.default_rng(228566)
 fibre=rng.standard_normal((560,1920),dtype='float32')
 for n,src in grab([222,225,229]):
  if n<227:torn(st,n-1,n+2,src,fibre)
  else:
   # Left-to-right dry haze on the new view. Exclude the standing tree,
   # the upper ribbon, the moving figure and the rocks from this deposit.
   g=src[:,:,1].astype('float32')
   f=unit((969.-X)/121.)*unit((Y+80.-X*.17)/42.)*unit((Y-287.)/107.+unit((390.-X)/101.))
   v=unit((225.-g)/148.)*f*.74
   dark=74.+fibre*1.53
   pigment=c.merge((dark+18.,dark,dark-13.))
   crop(st,'M03_Deposit_227',u8(np.dstack((pigment,v*255.))),10.3,227,231)
 blizzard(st,218,224,[0.,.12,.29,.66,.72,.72],unit((X-984.+Y*.2)/402.),1.92)
 blizzard(st,224,227,[.81,.78,.75],unit((X-940.)/323.),1.92)
 blizzard(st,227,235,[.55,.50,.46,.42,.14,.12,.10,.064],1.,10.28)
 st.dump('light.json')
if __name__=='__main__':build()
