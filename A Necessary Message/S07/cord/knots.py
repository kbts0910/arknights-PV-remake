"""The crown, crossing, return and two eyelets are freehand patches.
They are drawn on a stationary sheet. Edge and paint have independent keys.
Editable shape paths use half-pixel contour coordinates relative to each patch.
"""
from .surface import *
from scipy.ndimage import distance_transform_edt
J=D/'joints';J.mkdir(exist_ok=True,parents=True)
WINDOWS={
 'Crown':[(624,62),(1457,62),(1457,339),(1267,339),(1248,546),(813,546),(813,387),(624,387)],
 'Cross':[(408,1126),(743,1126),(743,1297),(594,1460),(408,1460)],
 'Return':[(0,1425),(168,1425),(168,1621),(285,1621),(285,2298),(0,2298)],
 'Eyelet':[(912,1634),(1032,1522),(1342,1522),(1342,1915),(1450,2224),(1450,2304),(932,2304)],
 'Button':[(1505,1672),(1787,1672),(1787,2298),(1383,2298),(1383,1896),(1505,1896)]}
def window(name):
 p=np.asarray(WINDOWS[name],np.int32)
 return c.boundingRect(p)
def shade(name):
 x,y,w,h=window(name)
 mask=np.zeros((h,w),np.uint8)
 c.fillPoly(mask,[np.array(WINDOWS[name],np.int32)-[x,y]],1)
 p=c.copyMakeBorder(mask,1,1,int(x>0),1,c.BORDER_CONSTANT)
 field=c.distanceTransform(p,c.DIST_L2,3)[1:-1,int(x>0):-1]
 return ease(field,2.,22.)
def region(name):
 x,y,w,h=window(name)
 times=book()['time']
 m=np.where((book()['offset']+816.>y-27.)&(book()['offset']<y+h+28.))[0]
 return times[m]
def sample(name,n):
 x,y,w,h=window(name);d=offset(n)
 # The gate is fractional after camera travel.
 u=round(d);lo=max(0,u-y);hi=min(h,u+816-y)
 if hi<=lo:return None
 a=src(n)[y-u+lo:y-u+hi,x:x+w].copy()
 return lo,hi,a
def silhouettes(value):
 # Supersample the local wet edge, then resample it as polygons.
 q=c.resize(value,None,fx=2,fy=2,interpolation=c.INTER_CUBIC)
 curves=c.findContours((q>.5).astype(np.uint8),c.RETR_LIST,c.CHAIN_APPROX_SIMPLE)[0]
 out=[]
 for p in curves:
  if abs(c.contourArea(p))<4.:continue
  g=c.approxPolyDP(p,1.31,True)
  if len(g)>=3:out.append(g.reshape(-1,2).tolist())
 return out
def signed(shape,paths):
 r=np.zeros((shape[0]*2,shape[1]*2),np.uint8)
 if paths:c.fillPoly(r,[np.array(p,np.int32) for p in paths],255,lineType=c.LINE_AA)
 if not r.any():return np.full(shape,-40.,'float32')
 a=c.resize(r,shape[::-1],interpolation=c.INTER_AREA)
 k=(a>143).astype(np.uint8)
 s=c.distanceTransform(k,c.DIST_L2,3)-c.distanceTransform(1-k,c.DIST_L2,3)
 return np.clip(s*.85+(a.astype('float32')/255.-k)*1.05,-24.,24.)
def extend(q,m):
 # Find the nearest full-colour swatch for the fringe of a drawing.
 if not m.any():return None
 ix=distance_transform_edt(~m,return_indices=True,return_distances=False)
 e=q[ix[0],ix[1]]
 mark=(~m).astype('uint8')
 return np.where(m[:,:,None],q,c.GaussianBlur(e,(0,0),1.66))
def art(name):
 x,y,w,h=window(name)
 display=region(name)
 # Key drawings are made on twos. Never carry a frame boundary into the next drawing.
 t=display[::2].tolist()
 if t[-1]!=int(display[-1]):t.append(int(display[-1]))
 if name=="Eyelet":t=sorted(set(t+[2855,2856,2858]))
 t=[int(n) for n in t if sample(name,n) is not None]
 # Composite outside-gate rows from the closest exposure of the same knot.
 rows=[]
 for n in t:
  lo,hi,u=sample(name,n)
  rows.append((lo,hi,u))
 guide={'window':list(WINDOWS[name]),'box':[x,y,w,h],'drawings':{},'paint':[]}
 for i,n in enumerate(t):
  A=np.empty((h,w,3),np.uint8)
  ok=np.zeros(h,bool);coverage=np.zeros((h,w),'float32')
  for j in sorted(range(len(t)),key=lambda j:abs(t[j]-n)):
   lo,hi,tile=rows[j]
   iy=np.flatnonzero(~ok[lo:hi])
   if not len(iy):continue
   A[lo+iy]=tile[iy]
   ok[lo:hi]=True
   if ok.all():break
  if not ok.all():
   active=np.flatnonzero(ok)
   A[:active[0]]=A[active[0]]
   A[active[-1]+1:]=A[active[-1]]
  delta=offset(n)-round(offset(n))
  A=c.warpAffine(A,np.float32([[1,0,0],[0,1,delta]]),(w,h),flags=c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
  b,g,r=c.split(A.astype('float32'))
  v=unit((249.-b+.41*(247.-g)-9.)/185.)
  full=c.dilate(v,np.ones((7,7),'uint8'))
  value=unit((v-.025)/np.maximum(full-.021,.65))
  guide['drawings'][str(n)]=silhouettes(value)
  flicker=name=='Eyelet' and 2854<=n<=2860
  if i%2 and i<len(t)-1 and not flicker:continue
  # This patch only receives pigment, never the paper surrounding it.
  mask=c.erode(((value>.92)&(b<164.)&(r-b>12.)).astype('uint8'),np.ones((3,3),'uint8')).astype(bool)
  if not mask.any():continue
  tex=extend(A,mask)
  support=c.dilate((value>.25).astype('uint8'),np.ones((39,39),'uint8'))
  tex[support==0]=[55,109,205]
  save(J/f'Vermilion_{name}_{n}.png',tex)
  guide['paint'].append(n)
 print(name,len(t),'paths',len(guide['paint']),'pigments',flush=True)
 return guide
def extract():
 paths={name:art(name) for name in WINDOWS}
 (J/'outlines.json').write_text(json.dumps(paths,separators=(',',':')),encoding='utf-8')
@functools.lru_cache(None)
def outlines():return json.loads((J/'outlines.json').read_text(encoding='utf8'))
@functools.lru_cache(14)
def skin(name,n):
 x,y,w,h=window(name)
 return signed((h,w),outlines()[name]['drawings'][str(n)])
@functools.lru_cache(14)
def paints(name,n):
 return read(J/f'Vermilion_{name}_{n}.png')
def key_pair(keys,n):
 k=np.array(keys)
 if n<=k[0]:return int(k[0]),int(k[0]),0.
 if n>=k[-1]:return int(k[-1]),int(k[-1]),0.
 idx=np.searchsorted(k,n)
 a,b=map(int,k[idx-1:idx+1])
 return a,b,(phase(n)-phase(a))/(phase(b)-phase(a))
@functools.lru_cache(None)
def grain(name):
 x,y,w,h=window(name)
 rng=np.random.default_rng(8119+list(WINDOWS).index(name))
 def rough(length):
  return c.resize(rng.standard_normal((h//length+1,w//length+1)).astype('float32'),(w,h),interpolation=c.INTER_CUBIC)
 f=rough(22)*.63+rough(7)*.29+rough(3)*.17
 g=rough(33)*.81+rough(5)*.31
 V,U=np.indices((h,w),'float32')
 return U,V,f,g,shade(name)
def joint(n,name):
 x,y,w,h=window(name)
 ix=outlines()[name]
 d=offset(n);y0=round(y-d)
 lo=max(-y0,0);hi=min(h,816-y0)
 if lo>=hi:return None
 a,b,f=key_pair(list(map(int,ix['drawings'])),n)
 mask=c.addWeighted(skin(name,a),1-f,skin(name,b),f,0.)
 A=unit(.5+mask*.72)
 if A[lo:hi].max()<.001:return None
 X,Y,v,u,clip=grain(name)
 # Independent small fields for the bristles, the two pigments and the surface.
 k,l,s=key_pair(ix['paint'],n)
 t=phase(n);wav=math.sin(.183*t);cos=math.cos(.112*t)
 dx=(u*.7+v*.61)*cos;dy=(v*.97-u*.25)*wav
 m=unit(s+(u*.14-v*.19)*s*(1-s)*3.)
 dry=c.remap(paints(name,k),X+dx+s*2.15,Y+dy-s*3.1,c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 wet=c.remap(paints(name,l),X+dx-(1.-s)*2.15,Y+dy+(1.-s)*3.1,c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 col=c.blendLinear(dry,wet,1.-m,m)
 col=c.addWeighted(col,1.39,c.GaussianBlur(col,(0,0),1.2),-.39,0)
 A=c.GaussianBlur(A,(3,3),.54)*clip
 mat=np.dstack([col,u8(A*255.)])
 # Keep edge RGB populated for the fractional camera pass.
 mat=c.warpAffine(mat,np.float32([[1,0,0],[0,1,y-d-y0]]),(w,h),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)[lo:hi]
 ix0=c.findNonZero(mat[:,:,3])
 if ix0 is None:return None
 l,t,r,z=c.boundingRect(ix0)
 mat=mat[t:t+z,l:l+r].copy()
 mat[mat[:,:,3]==0]=0
 return mat,x+l,y0+lo+t
def compose(n):
 q=blank(n)
 for name in WINDOWS:
  p=joint(n,name)
  if p is None:continue
  mat,x,y=p;h,w=mat.shape[:2]
  over(q[y:y+h,x:x+w],mat)
 return q
def compare(ids):
 for n in ids:
  q=compose(n)
  ref=src(n)
  save(Q/f'tied_{n}.jpg',np.vstack((ref,q)))
  print(n,'mean',round(c.absdiff(ref,q).mean(),3),'spills',int(((q[:,:,0]<145)&(ref[:,:,0]>215)).sum()),'holes',int(((q[:,:,0]>220)&(ref[:,:,0]<138)).sum()),flush=True)
def bake_joints():
 s=Stack(J,2683,2875)
 for n in range(2683,2876):
  if step(n)==step(n-1):continue
  for i,name in enumerate(WINDOWS):
   p=joint(n,name)
   if p is None:continue
   mat,x,y=p
   s.still(f'{name}_{n}',mat,290+i,n,n+int(step(n)==step(n+1)),x=x,y=y)
  if n%10==0:print('exposed',n,len(s.layers),flush=True)
 s.dump()
if __name__=='__main__':
 if 'extract' in sys.argv:extract()
 if 'eye' in sys.argv:
  a=outlines();a['Eyelet']=art('Eyelet')
  (J/'outlines.json').write_text(json.dumps(a,separators=(',',':')),encoding='utf-8')
 if 'bake' in sys.argv:bake_joints()
 if (frames:=[int(n) for n in sys.argv[1:] if n.isdigit()]):compare(frames)
