"""Individual paint cut-outs, underpainting and exposure transitions."""
from cuts import *
from specks import suppress
INK=(3549,3555,3570,3584,3587,3588,3606,3618,3633,3637,3641,3644,3646,3648,3650,3652,3654,3656,3658,3660)
BASES=(3549,3555,3570,3584,3587,3588,3618,3633,3637,3641,3644,3646,3648,3650,3652,3654,3656,3658,3660)
GROUP=(220,78,1560,1116)
def trace_all():
 rows=[]
 for tag,z,*paths in CUTS:
  pts=np.concatenate([path(p) for p in paths],axis=0)
  pad=32
  x,y=np.minimum(pts.min(0),pts.max(0)).astype(int)-pad
  l,t=max(x,0),max(y,0)
  r,b=np.minimum(np.int32(pts.max(0))+pad,DIMS)
  field=shape(*paths,where=(l,t),size=(r-l,b-t),feather=.66)
  rows.append((tag,z,(l,t,r,b),field))
 return rows
def underbase():
 x,y=rectmap(PLATE)
 img=suppress(atlas().copy())
 # The upper seven rows of the character art enter at the very end,
 # after the fill has gone to navy. Extend pigment across the shutter.
 img[78:97]=img[97:116][::-1]
 d=area(np.maximum(0.,np.minimum(1080.,y)),(192,116))
 base=up(background(3618,area(x,(192,116)),np.clip(d,170.,877.)),DIMS)
 diff=np.max(abs(U(img)-base),axis=2)
 alpha=fade(diff,2.,10.)*.78+fade(diff,4.,19.)*.22
 alpha=np.maximum(alpha,cv.dilate(fade(diff,16.,54.),None,iterations=3))
 alpha=np.maximum(alpha,fade(soft(fade(diff,13.,42.),4.8),.045,.24))
 alpha=blur(alpha,.42)
 # Avoid a sudden edge at the limit of the registered painted area.
 alpha*=fade(y,70.,78.)*fade(y,1104.,1055.)
 return img,alpha
def split(show=False):
 ink,opaque=underbase()
 palette=np.zeros_like(ink)
 all_paths=trace_all()
 cover0=np.zeros_like(opaque)
 rows=[]
 rng=np.random.default_rng(750)
 for tag,z,rect,m in all_paths:
  dst=box(rect)
  front=cover0[dst]
  amt=3 if tag.startswith('Pilot') else 2
  if tag.startswith('Satin'):amt=1
  # Keep a three pixel overlap behind each silhouette.
  block=cv.erode(np.uint8(front>.92),None,iterations=amt)
  edge=clip(1.-blur(U(block),.63))
  if tag.startswith('Trail'):m=blur(m,1.35)
  mask=m*opaque[dst]*edge
  color=rng.integers(60,255,3)
  if tag=='Trail.Snow':color=np.array([204,181,93])
  palette[dst][(m>.25)&(front<.36)]=color.astype(np.uint8)
  rows.append((tag,z,rect,mask))
  np.maximum(front,m,front)
 if show:
  q=palette.copy()
  q=u8(q*.6+U(ink)*.4)
  sx=soft(opaque*fade(215.-U(gray(ink)),3.,48.),.76)
  remainder=clip(1.-cover0)*sx
  roi=box(GROUP)
  shade=196.+.27*U(ink)
  preview=u8(ink*(cover0*opaque)[:,:,None]+shade*(1.-cover0*opaque)[:,:,None])
  palette=u8(q*opaque[:,:,None]+shade*(1.-opaque)[:,:,None])
  # Paint uncovered portions bright cyan for manual inspection.
  issues=u8(U(ink)*(1.-remainder*.88)[:,:,None]+remainder[:,:,None]*U([248.,192.,11.]))
  for name,v in [('flats',palette),('ink',preview),('gaps',issues)]:dump(name,v[roi])
  print('uncovered darkness',np.sum(remainder[roi]>.14))
  for tag,z,rect,mask in rows:
   print(tag,int(np.sum(mask)))
 return ink,rows


def calibrate(n,v,ink):
 # Split the camera illumination into corrections for the dark and light
 # inks. Each light patch receives a robust average over ~45 native pixels.
 # Do not add the structural residual (edges, brush flecks) to the art.
 base=corrected(ink,n)
 if n==N0:return base
 source,valid=sampler(n,v)
 valid=area(U(valid),(640,384))
 a=area(U(base),(640,384))
 t=area(U(source),(640,384))
 diff=t-a
 ok=valid/(1.+(np.mean(abs(diff),axis=2)/14.)**2)
 def weight(selector):
  valid=ok*selector
  div=blur(area(valid,(64,38)),1.05)
  out=blur(area(valid[:,:,None]*diff,(64,38)),1.05)
  tonemap=out/(div+.035)[:,:,None]
  return tonemap
 light=fade(gray(a),70.,229.)
 dark=weight(1.-light);bright=weight(light)
 split=fade(gray(U(base)),70.,229.)[:,:,None]
 ret=up(dark,DIMS)*(1.-split)+up(bright,DIMS)*split
 if n in (3549,3587,3588,3647,3652):
  dump('tonemap'+str(n),u8(128.+np.hstack([up(dark,(320,190)),up(bright,(320,190))])*5.))
 return u8(U(base)+.94*ret)
def export(p,tag,z,n,anchors,rect,mask,rgb):
 # The companion plate stays on at 100% behind the incoming one. A two
 # pixel underlap on the contours prevents a flash-through at a seam.
 l,t,r,b=rect
 signed=[]
 useful=False
 for k,a in exposure(n,anchors):
  m=chain(camera(k),move(l,t))
  w=transform([[0.,0.],[r-l,b-t]],m)
  if w[1,1]>=129. and w[0,1]<=951.:useful=True
  signed.append(affinekey(k,m,a))
 if not useful:return
 name='%s.%d'%(tag,n)
 ref=save(name,paint(rgb,mask))
 p.place(name,ref,z+.0012*anchors.index(n),signed,role=tag.split('.')[0].lower(),element=tag,palette=n)
def make():
 p=Plan()
 ink,rows=split(True)
 for n,v in grab(INK):
  tone=calibrate(n,v,ink)
  for tag,z,rect,mask in rows:
   anchors=BASES if tag.startswith(('Watch','Trail')) else INK
   if n in anchors:export(p,tag,z,n,anchors,rect,mask,tone[box(rect)])
  print('paint',n,len(p.layers),flush=True)
 p.finish('painting')
if __name__=='__main__':make()
