"""Pass the heat-blurred wall and its close spectators between F4081 and F4113."""
from crowd import *
ART=D/'street'
def ridge(n,paint):
 # Prior and image contrast jointly position the pressure of a hot edge.
 prior=silhouette(n)
 y0=np.argmax(prior>119,axis=0).astype('float32')
 y0[prior.max(axis=0)<=119]=862.
 yy=np.arange(816,dtype='float32')[:,None]
 g=blur(paint[:,:,1].astype('float32'),2.55)
 contrast=c.Sobel(g,c.CV_32F,0,1,ksize=3,scale=-.125)
 score=contrast*fade(g,70.,155.)*fade(np.abs(yy-y0),107.,43.)
 at=np.argmax(score,axis=0)
 peak=score[at,np.arange(1920)]
 gain=fade(peak,.63,3.9)
 line=at*gain+y0*(1-gain)
 line=c.medianBlur(line[None,:].astype('float32'),5)[0]
 return yy-line[None,:]

def cloudcolour(st,n,end,plate,depth):
 # The lens field is authored as a 160 by 68 colour mesh. Measure only
 # sky samples, never the masonry. Carry their gradient down behind it.
 f=fade(depth,-26.,-90.)
 field=diffuse(plate,f,(19.,5.,1.6,.41),12)
 mesh=c.resize(field,(160,68),interpolation=c.INTER_AREA)
 mesh=c.copyMakeBorder(mesh,1,1,1,1,c.BORDER_REPLICATE)
 st.still('StreetSun_'+str(n),mesh,2,n,end,-6.5,125.5,1.,12.)
 sky=np.zeros_like(plate)
 draw(sky,mesh,[-6.5,125.5-256.,12.,1.,0.])
 # Fine luminous streaks run past the exposure centre, detached from
 # both the sky gradient and the crimson wall. Do not imprint the rails.
 if n>=4086:
  x,y,r,b=267,0,1781,723
  sl=np.s_[y:b,x:r]
  local=plate[sl];bg=sky[sl]
  v=local.astype('float32')-bg
  a=fade(depth[sl],-28.,-85.)*fade(v[:,:,1],-15.,-4.)
  spark=mattecut(local,bg,a,5.5,.017)
  stamp(st,'StreetStreaks_'+str(n),spark,6,n,end,x,y)
  overlap(sky,spark,x,y)
 return sky

def channels(st,n,end,plate,sky,depth):
 # Separate the sharp rail catches from the flame-softened facades.
 p=plate[:,:,1];d=blur(p,4.2).astype('float32')-p
 v=sky[:,:,1].astype('float32')-p
 gate=fade(depth,38.,-6.)*fade(depth,-115.,-76.)*fade(p.astype('float32'),65.,130.)
 marks=c.dilate(fade(d,1.4,6.7)*fade(v,3.,19.)*gate,np.ones((7,7),'uint8'))
 if n<4086:return
 l,t,r,b=bbox(marks>.10,4)
 if l>=r or t>=b:return
 sl=np.s_[t:b,l:r]
 sep=mattecut(plate[sl],sky[sl],blur(marks[sl],.9),5.,.018)
 stamp(st,'StreetRails_'+str(n),sep,11,n,end,l,t)
 overlap(sky,sep,l,t)
def slabs(st,n,end,plate,sky,depth):
 # The hidden lower faces are solid. Along the roof, extract only the
 # transition from cloud to masonry, including the anisotropic streak.
 bg=sky.astype('float32')
 d=plate.astype('float32')-bg
 value=np.max(np.abs(d),axis=2)
 bound=np.max(np.maximum(d/(256.-bg),-d/(1.+bg)),axis=2)
 a=np.maximum(bound,fade(value,4.,58.))
 a*=fade(depth,-91.,-48.)*fade(value,2.,8.)
 a=np.maximum(a,fade(depth,-3.,44.))
 paint=cut(a,plate,sky)
 block=Cuts(st,n,end,paint,'Street')
 p=position('ArrowSlit',n)
 if p is not None:
  x,y,s,h=p
  pts=np.float32([[-29,51],[87,22],[103,89],[-27,127]])*[s,h]+[x,y]
  group=fade(plate[:,:,1].astype('float32'),154.,207.)
  block.cut('Eye',48,pts,4.,group)
 for tag,v in walls(n):
  z=36-list(ARCH).index(tag) if tag!='Bridge' else 24
  block.cut(tag,z,v,3.)
 # Assign overshooting edge trails to the backlit parapet behind the
 # tower planes, retaining directional blur during the quickest movement.
 block.cut('Afterglow',18)
def exposure(st,n,end,pic):
 plate=streetfront(st,n,end,pic)
 depth=ridge(n,plate)
 sky=cloudcolour(st,n,end,plate,depth)
 channels(st,n,end,plate,sky,depth)
 slabs(st,n,end,plate,sky,depth)
def prepare(subset=None,folder=ART):
 st=stack(folder,B1+1,C1)
 for n,end,q in paintings(subset):
  exposure(st,n,end,q)
  print(n,len(st.layers),flush=True)
 st.dump()
def examine(folder=ART,ids=None):
 scene=Scene([folder/'layers.json'])
 if ids is None:ids=[4088,4090,4093,4095,4097,4100,4103,4107,4110,4111,4112,4113]
 boards=[]
 for n,src in frames(ids):
  p=scene.render(n)
  diff=c.absdiff(p,src)
  print('street',n,'mean',np.round(diff.mean(0).mean(0),3),'p99',np.round(np.percentile(diff,[95.,99.,99.95]),2),flush=True)
  boards.append(fit(np.hstack([p,u8(diff*6.)]),.35))
 for k in range(0,len(boards),6):save(R/('Street%d.jpg'%(k//6)),np.vstack(boards[k:k+6]))
if __name__=='__main__':
 prepare()
 examine()
