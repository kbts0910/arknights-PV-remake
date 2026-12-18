"""Overhead scene. Keep hidden ribs, changing lens flare and near stones separate."""
from bed import *
TEST=[4714,4754,4762,4764,4788,4809]
@lru_cache(4)
def cleanref(n):return full(n)
def tosource(name,n,prior):
 return (homogeneous(move(name,n))@np.linalg.inv(homogeneous(move(name,prior))))[:2]
def ribbon(st,n,e,src,underrow,ink,forms):
 if n<4762:return None
 # Covered surfaces get the scattered light measured to each side of the inscription.
 limit=594
 edge=src[:limit]
 mask=(1-forms.broad(1)[:limit])*(1-ink.mask[:limit])
 residual=edge.astype('float32')-underrow[:limit]
 grey=np.max(edge,2).astype('float32')
 k=fade(grey,114.,52.)*mask
 raw=u8(residual+48.)
 a=weighted(raw,k,6,(36.,22.,11.,5.6,2.6,1.8)).astype('float32')-48.
 strength=1. if n>=4764 else .44
 a=np.clip(a,0,30.)*strength
 a*=fade(np.arange(limit,dtype='float32')[:,None],580.,503.)[:,:,None]
 a=fit(a,1./6)
 alpha=np.max(a,axis=2)/152.
 alpha[alpha<.009]=0.
 light=np.dstack([u8(a/np.maximum(.01,alpha)[:,:,None]),u8(alpha*255.)])
 light[alpha<.009,:3]=0
 pad,x=halfpad(light,6)
 st.still('FallenHalation_'+str(n),pad,182,n,e,x,x,s=6)
 return showmini(light,6,height=limit)
def reversewash(img,wash):
 if wash is None:return img.copy()
 q=img.copy();z=q[:len(wash)]
 a=wash[:,:,3].astype('float32')[:,:,None]/255.
 z[:]=u8((z.astype('float32')-a*wash[:,:,:3])/(1.-a))
 return q
def visible(p,wash):
 if wash is not None:over(p[:len(wash)],wash)
 return p
def hidden(n,base,wash,mask):
 if n<4762:return None
 # Recover foreshortened grooves using each surface's own motion,
 # with the unlettered fragment at the start of the overhead shot.
 prior=4754
 patch=base.copy()
 weight=np.zeros(mask.shape,'float32')
 labels=['Profile','Spall','Leaf','Crest','UpperRib','Buckle','Spine']
 for label in sorted(labels,key=lambda v:PIECES[v][0]):
  points=worldshape(label,n)
  l,t=np.maximum([0,0],np.floor(points.min(0)).astype('int32')-6)
  r,b=np.minimum([1920,603],np.ceil(points.max(0)).astype('int32')+6)
  if l>=r or t>=b:continue
  region=np.s_[t:b,l:r]
  if not np.any(mask[region]):continue
  H=tosource(label,n,prior);H[:,2]-=[l,t]
  layer=warpim(cleanref(prior),H,(r-l,b-t),c.INTER_CUBIC)
  m=poly(points,2,(b-t,r-l),offset=(l,t))
  patch[region][m>.5]=layer[m>.5]
  weight[region]=np.maximum(weight[region],m*.86)
 visible(patch,wash)
 return patch,weight
def darkshape(n,sz,offset):
 x,y,s=tween({4714:[729,683,1.],4730:[782,649,1.],4754:[883,594,1.],
               4764:[925,564,1.],4780:[990,531,1.],4809:[1103,472,1.04]},n)
 points=np.float32([[-102,-36],[-90,-66],[-46,-98],[-17,-107],[1,-94],[28,-69],[72,-43],
                    [81,-7],[62,52],[40,93],[-6,101],[-50,88],[-70,35],[-49,-8],[-81,-4]])
 return poly(curve(points*s+[x,y]),7,sz,offset)
def clear_chip(st,n,e,im):
 # The charcoal chip travels faster than the exposed gold face underneath it.
 # Trace just its dark lobe so it cannot drag the feather along with it.
 cx,cy=tween({4714:[729,683],4754:[883,594],4809:[1103,472]},n)
 l,t=round(float(cx))-176,round(float(cy))-173
 r,b=l+349,t+351
 sl=np.s_[t:b,l:r]
 src=im[sl]
 m=darkshape(n,(b-t,r-l),(l,t))
 mask=m*fade(src[:,:,2].astype('float32'),78.,22.)
 if not np.any(mask>.1):return
 diffuse=weighted(src,fade(mask,.18,.01),2,(26.,12.,7.,3.,1.7))
 H=tosource('Leaf',n,4714);H[:,2]-=[l,t]
 uk=warpim(cleanref(4714),H,(r-l,b-t),c.INTER_CUBIC)
 silhouette=poly(worldshape('Leaf',n),8.,(b-t,r-l),(l,t))
 risk=fade(uk[:,:,2].astype('float32'),25.,81.)*silhouette
 # The chip covers both the foil ridge and a near-black gap. A second
 # projected sample protects the gap from warm light leaking across the foil.
 opp=tosource('Bridge',n,4809);opp[:,2]-=[l,t]
 bridge=warpim(cleanref(4809),opp,(r-l,b-t),c.INTER_CUBIC)
 shaded=np.minimum(diffuse,bridge+np.float32([2.,3.,4.]))
 field=shaded*(1.-risk[:,:,None])+uk*risk[:,:,None]
 a=fade(mask,.06,.72)[:,:,None]
 shadow=u8(field*a+src*(1.-a))
 plume=mattecut(src,shadow,1.,threshold=2.1,allow=.008)
 stamp(st,'FallenForeground_'+str(n),plume,163,n,e,l,t)
 src[:]=shadow
def shade(st,n,e,f,base,target):
 # Skylight weakens at the edges of the dolly and follows the rotating shadow.
 # Fit a low-resolution field to exposed ground only. Do not sample the torso.
 s=8
 ground=fit(base,1./s)
 surface=fit(target,1./s)
 d=surface.astype('float32')-ground
 signal=fade(np.max(np.abs(d),axis=2),24.,8.)*(1.-f.broad(s))
 gain=weighted(u8(d+100),signal,1,(15.,7.,3.4,1.65,.87)).astype('float32')-100.
 level=mattecut(u8(ground+gain),ground,1.,threshold=.85,allow=.005)
 wash=plane(st,'FallenRakingLight',level,35,n,e,s)
 over(base,wash)
def scatter(st,n,e,w,img,bg):
 # Flecks on the rough stone far below the cut edge.
 energy=c.cvtColor(c.absdiff(img,bg),c.COLOR_BGR2GRAY)
 active=np.uint8((energy>=8)&(w.left>0))
 grains=grow(active,2)
 # Group at distinct depths to leave the letter and forearm tracks available.
 for label,z,t,b in [('SurfaceMica',36,0,623),('DeepMica',37,623,1080)]:
  patch=w.rgba[t:b].copy()
  patch[:,:,3]=w.left[t:b]*grains[t:b]
  patch[patch[:,:,3]==0,:3]=0
  stamp(st,'Fallen'+label+'_'+str(n),patch,z,n,e,0,t)
def body(n):
 f=material(n)
 f.items=[obj for obj in f.items if obj.name!='GoldChip']
 # Recover the revealed amber chip under a shadow moving independently above the leaf.
 moving(f,'Pendant',135,{4714:[694,712,1.,-2],4730:[741,679,1.,-2],4754:[817,624,1.,0],4780:[915,577,1.,0],4809:[1010,526,1.,0]},
    [-71,-39,43,-44,59,6,42,31,-56,48],4.5)
 return f
def buildfallen(ids=None):
 underrow=Scene([D/'terrain/layers.json'],origin=0,h=1080)
 st=stack(D/('preview' if ids else 'fallen'),LO,HI)
 st.layers.extend(underrow.layers)
 poses=dict(takes(LO,HI))
 for n,src in frames(ids if ids else list(poses)):
  e=poses[n];f=body(n)
  base=underrow.render(n)
  typ=Press(n,src)
  wash=ribbon(st,n,e,src,base,typ,f)
  candidate=hidden(n,base,wash,typ.mask)
  neutral=typ.clear(src,candidate)
  target=reversewash(neutral,wash)
  radiance(st,n,e,neutral,visible(target.copy(),wash),None,'Fallen')
  clear_chip(st,n,e,target)
  shade(st,n,e,f,base,target)
  ink=mattecut(target,base,1.,threshold=3.8,allow=.016)
  work=separate(st,n,e,f,ink)
  scatter(st,n,e,work,target,base)
  typ.print(st,e,src,neutral)
  if ids:
   actual=overview(st,n,src)
   q=fit(np.hstack([neutral,target]),.376)
   save(R/('Hidden%d.jpg'%n),q)
  elif n%8==0:st.dump('progress.json')
  print('paint',n,e,len(st.layers),flush=True)
 if ids is None:st.dump()
if __name__=='__main__':buildfallen(TEST if 'proof' in sys.argv else None)
