"""Transparent lighting filters for the fast dissolve and the west edge.

A small grid estimates the broad warm haze and cold shadows separately from
the ink geometry. This is lighting only. There are at most 42 by 24 colour
nodes per camera exposure. No portrait detail is written to a filter.
"""
from colour import *
from pigment import *
def haze(v,q,weight,n):
 # Coarse source and arrival colours of the light, excluding the intense
 # pressed ink, its grain and any brilliant flying flakes.
 shape=(42,24)
 w=U(weight)
 d=U(v)-U(q)
 w/=1.+(np.mean(abs(d),axis=2)/46.)**2
 z=area(w,shape)
 delta=area(w[:,:,None]*d,shape)
 stock=area(w[:,:,None]*U(q),shape)
 anchor=blur(z,1.15)
 density=blur(z,.62)
 t=fade(density,.035,.32)[:,:,None]
 gap=blur(delta,.62)/(density+.004)[:,:,None]*t+blur(delta,1.77)/(blur(z,1.77)+.002)[:,:,None]*(1.-t)
 mean=blur(stock,.83)/(blur(z,.83)+.002)[:,:,None]
 strength=fade(anchor,.009,.062)[:,:,None]
 # A broad, translucent warm or cool film over the painting.
 if 4379<=n<=4416:
  left=fade(np.arange(shape[0],dtype=U),15.,8.)[None,:,None]
  strength*=.58+.42*left
 else:strength*=.86
 gap=np.maximum(np.minimum(gap*strength,37.),-37.)
 amount=np.maximum(gap/np.maximum(29.,255.-mean),-gap/np.maximum(32.,mean)).max(2)
 amount=clip(blur(amount,.43)*1.14)
 amount*=fade(np.mean(abs(gap),axis=2),.9,4.3)
 col=mean+gap/np.maximum(amount[:,:,None],.022)
 # Feather back towards the pigment close to zero opacity.
 col=np.minimum(255.,np.maximum(col,0.))
 col0=blur(col*amount[:,:,None],.36)/(blur(amount,.36)+.0004)[:,:,None]
 return paint(up(col0,(192,108)),clip(up(amount,(192,108))))
def build():
 sc=scene(['sweep','glints','march','air'])
 p=Plan();x,y=screen()
 for n,v in grab(samples(range(4376,4417))):
  stage=sc.render(n)
  brightness=gray(v)
  if n<4379:
   avoid=exclude_near(4375)>0
   k=(x>580)&(x<1345)&(y<959)&(brightness<85)
   ok=(~k)&((x>303)|(brightness<199))
   ok&=~((x>1239)&(x<1449)&(y>306)&(y<604))
   if n==4378:ok&=~remove_white(n,v)
  else:
   ok=(~remove_white(n,v))|((x<510)&(brightness<206))
   ok&=~((x<500)&(brightness>196))
   ok&=~((x>1002)&(y>466)&(y<598))
  wt=cv.erode(np.uint8(ok),None,iterations=3)
  transfer=haze(v,stage,wt,n)
  transfer=cv.copyMakeBorder(transfer,2,2,2,2,cv.BORDER_REPLICATE)
  name='B.Light.West.'+str(n)
  p.expose(name,save(name,transfer,auto=False),12.7,n,n+1 if n+1 in HOLD else n,-15.5,-15.5,s=10.,role='lighting')
  if n%6==0:print('diffusion',n,flush=True)
 p.finish('veil')
if __name__=='__main__':build()
