"""Lay the photographed brush texture on a horizontal snow plane.
Master UVs come from the low angle at F4911 and are valid across the tilt."""
from .paint import *
LEVEL=4911
OX,OY=-384,116
SX,SY=2688,1376
def card(n):
 # Texel centres -> world XY, then the tilted view for exposure n.
 return rectify(n)@np.linalg.inv(rectify(LEVEL))@np.array([[1.,0.,OX],[0.,1.,OY],[0.,0.,1.]])
def footprint():
 # The axial sampling of projected UV is nonlinear. Place more mesh rows
 # on the distant part of the snow, near the horizon.
 u,v=np.meshgrid(np.linspace(0.,1.,69),np.geomspace(96.,96.+SY,64))
 v=(v-96.)/SY
 x,y=ground(LEVEL,OX+u*SX-.5,OY+v*SY-.5)
 return surface('Ice',u.shape,(x,y,x*0.),(u,1.-v))
def diffuse():
 y,x=np.indices((SY,SX),dtype='float32')
 x+=OX;y+=OY
 p=np.stack([x,y],axis=-1)
 shift=rectify(REF)@np.linalg.inv(rectify(LEVEL))
 m=c.perspectiveTransform(p,shift)
 u=m[:,:,0];v=m[:,:,1]
 z=top('Snow',u)
 alpha=u8(255.*ease(v-z,14.,43.))
 # A weighted stack of clean exposure details. The horizon, the dark boots,
 # and the near shadow are held out of the albedo. Highlight motion is
 # fitted later as lighting, and is not printed into the diffuse ground.
 lo=np.zeros((SY,SX,3),'float32');tw=np.zeros((SY,SX),'float32')
 peak=np.zeros_like(lo);pw=np.zeros_like(tw)
 for n in [4904,4908,4911,4914,4921,4930,4948,4960,4968,4982]:
  T=rectify(n)@np.linalg.inv(rectify(LEVEL))
  warp=c.perspectiveTransform(p,T);rx=warp[:,:,0];ry=warp[:,:,1]
  q=c.remap(frame(n),rx,ry,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  exposure=np.interp(n,[4904,4908,4911,4914],[.43,.721,.961,1.])
  q=np.clip((q.astype('float32')-6.)/exposure+6.,15.,116.)
  # Blend overlapping exposures in linear UV coordinates for this plane.
  w=ease(rx,3.,46.)*ease(rx,1916.,1876.)*ease(ry,2.,21.)*ease(ry,813.,783.)
  w*=ease(v-z,1.,5.)
  w*=1.-ease(89.-np.abs(u-962.),3.,57.)*ease(677.-v,0.,50.)
  if n==4904:w*=.45
  small=c.resize(q,(336,172),interpolation=c.INTER_AREA)
  base=c.resize(c.GaussianBlur(small,(5,5),1.13),(SX,SY),interpolation=c.INTER_CUBIC)
  # Reduce the influence of the shaft passing across the sun.
  w*=1.-.91*ease(base[:,:,2]-base[:,:,0],23.,51.)
  w*=1.-.78*ease(abs(ry-430.),292.,402.)
  lo+=base*w[...,None];tw+=w
  # Choose the sharpest burst at grazing incidence.
  zweight=w*math.exp(-.5*((n-4912)/13.)**2)+w*.017
  detail=np.clip(q-base,-18.,25.)
  replace=zweight>pw
  pw[replace]=zweight[replace];peak[replace]=detail[replace]
  print('project',n,flush=True)
 low=lo/np.maximum(.0001,tw[...,None])
 low=ramp_fill(low,unit(tw*1.72))
 low[:,:,0]=np.clip(low[:,:,0],46.,94.)
 low[:,:,1]=np.clip(low[:,:,1],33.,81.)
 low[:,:,2]=np.clip(low[:,:,2],28.,81.)
 # Reverse the projection at the exposed lower cloak. Its furthest
 # points extend a few centimetres outside the footprint in the tilted view.
 # Blend across side samples taken at equal optical depths of the snow.
 hold=(ease(v-z,-5.,3.)*ease(v,659.,602.)*ease(u,856.,915.)*ease(u,1064.,1007.)).astype('float32')
 ix=np.s_[:660,940:1750]
 uu=u[ix]
 sign=ease(uu,859.,1056.)[...,None]
 def extend(a):
  l=c.remap(a,(x[ix]-OX-157.),y[ix]-OY,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  r=c.remap(a,(x[ix]-OX+156.),y[ix]-OY,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  b=l*(1.-sign)+r*sign
  a[ix]+=(b-a[ix])*hold[ix][...,None]
 extend(low)
 extend(peak)
 # Warm grooves lie obliquely to the shadow and gradually blur at both edges.
 grain=c.GaussianBlur(peak,(0,0),.58)
 full=np.clip(low+1.12*peak+.17*(peak-grain),14.,110.)
 save(S/'crystals.jpg',u8((full-26.)*2.93))
 save(S/'ice_mask.jpg',alpha)
 save(S/'depth_colour.jpg',u8(low*2.65))
 save(A/'Ice.png',np.dstack([u8(full),alpha]))
 base=c.GaussianBlur(full,(0,0),3.8)
 save(A/'SnowSoft.png',np.dstack([u8(base),alpha]))
def revision():
 # Refresh alpha only. This is equivalent to rebuilding both plates from scratch.
 y,x=np.indices((SY,SX),dtype='float32')
 m=c.perspectiveTransform(np.dstack([x+OX,y+OY]),rectify(REF)@np.linalg.inv(rectify(LEVEL)))
 z=top('Snow',m[:,:,0])
 mask=u8(255.*ease(m[:,:,1]-z,14.,43.))
 for k in ('Ice','SnowSoft'):
  p=read(A/(k+'.png'))
  p[:,:,3]=mask;save(A/(k+'.png'),p)
 save(S/'ice_mask.jpg',mask)
def gravel():
 # The strip between the furthest snows and the lower rocks keeps its
 # narrow etched edge as the nearby ground goes progressively out of focus.
 x,y=np.meshgrid(np.arange(-60,1980,dtype='float32'),np.arange(508,680,dtype='float32'))
 k=rho('Bank',x,y)
 samples=[]
 for n in [4949,4956,4962,4968,4972,4979,4983,4990,5011]:
  u,v=project(n,x,y,k)
  p=c.remap(frame(n),u.astype('float32'),v.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  samples.append(p)
 z=np.median(samples,axis=0).astype('float32')
 z+=np.clip(samples[3].astype('float32')-z,-6.,6.)*.34
 # Hillside texture is continuous behind the moving hem. Replace all
 # traces of the silhouette with brush marks running along the bank.
 yy=y-top('Snow',x)
 body=(ease(x,873.,909.)*ease(x,1049.,1016.)*ease(y,662.,616.)*ease(y,485.,502.))
 a=c.remap(z,x+60.-140.,y-508.+2.5,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 b=c.remap(z,x+60.+137.,y-508.+2.,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 blend=ease(x,888.,1018.)[...,None]
 shade=a*(1.-blend)+b*blend
 veil=ease(yy,46.,69.)[:,:,None]*.25
 colour=c.GaussianBlur(shade,(5,3),.75)
 z=z+(colour-z)*body[:,:,None]
 z=z*(1.-veil)+np.float32([62.,55.,52.])*veil
 mask=ease(yy,-40.,-17.)*ease(yy,91.,58.)
 alpha=u8(255.*mask)
 return np.dstack([u8(z),alpha])
def mist(n):
 return float(np.interp(n,[4895,4904,4911,4924,4938,4953,4968,4988,5001,5020,5057,5072,5113],[1.,.66,0.,0.,.13,.29,.56,.72,.82,.9,.977,1.,1.]))
def mount():
 st=Stack(D,START,END-1)
 add(st,'Moraine',gravel(),'Bank',5.94,-60,508,spacing=18)
 surf=footprint()
 metadata=dict(surface=surf,mesh='valley',relief='Snow')
 st.still('Crystals',A/'Ice.png',6.1,**metadata)
 st.track('SnowSoft',A/'SnowSoft.png',6.2,[[n,0.,0.,1.,mist(n),0.] for n in range(START,END)],**metadata)
 st.dump('snow.json')
def play(dst,o,p,n,origin=132):
 if o.get('relief')!='Snow':return terrain(dst,o,p,n,origin)
 tex=textures.get(o['file'])
 if p[3]<.0001:return True
 T=card(n)
 upper=max(0,int(project(n,960.,537.,.626)[1])-20)
 T[1]-=upper*T[2]
 result=c.warpPerspective(tex,T,(1920,816-upper),flags=c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
 over(dst[upper+132-origin:948-origin],result,p[3])
 return True
def preview():
 stack=Scene([D/'hills.json',D/'snow.json'])
 rows=[]
 for n in [4903,4908,4911,4915,4924,4933,4956,4968,4987,5020,5050,5105]:
  q=frame(n)
  art=stack.render(n,play)
  save(S/f'land_{n}.jpg',art)
  print(n,round(float(c.absdiff(art,q).mean()),3),flush=True)
  rows.append(fit(np.hstack([q,art]),.24))
 for j in (0,4,8):save(S/f'tundra_{j}.jpg',np.vstack(rows[j:j+4]))
if __name__=='__main__':
 if 'audit' not in sys.argv:
  if 'revise' in sys.argv:revision()
  elif 'mount' not in sys.argv:diffuse()
  mount()
 preview()
