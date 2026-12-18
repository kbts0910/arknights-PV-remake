"""Ribbons are cut into long developable strips with a small free-form
patch at each join. Stations are defined on the unfolded 1920 x 2432 drawing.
x stations run west to east, y stations north to south and u down the diagonal."""
from .pan import *
from scipy.ndimage import gaussian_filter, median_filter
# name, axis, guide [station, centre of the cross-section, approximate opening].
# Measurements are for the undeformed fabric, before the twist is restored.
STATIONS={
 'Lanyard':('y',[(350,772,112),(395,751,106),(505,729,109),(681,675,102),
  (835,610,101),(940,564,101),(1034,543,95),(1110,537,99),(1165,549,98)]),
 'High_Fly':('y',[(259,1305,76),(327,1351,89),(390,1426,117),(435,1499,111),
  (497,1601,39),(570,1656,74),(680,1741,83),(762,1817,78),(828,1883,62),
  (929,1952,62),(1103,2140,59)]),
 'Low_Fly':('x',[(126,1544,73),(180,1510,51),(246,1475,29),(316,1438,12),
  (390,1390,34),(452,1361,53)]),
 'Gather':('x',[(686,1240,111),(756,1174,113),(835,1118,140),(906,1036,110),
  (957,970,74),(990,951,38),(1045,962,43),(1126,1060,98),(1200,1118,109),
  (1266,1156,95),(1344,1140,90),(1480,1092,85),(1594,1089,82),(1684,1116,64),
  (1774,1167,52),(1839,1212,20),(1919,1245,39)]),
 # Diagonal measurement. u=(x+y)/2, v=(x-y)/2. A fold can turn from
 # horizontal to vertical in the span between these two knots.
 'Pendant':('u',[(1000,-347,44),(1025,-338,35),(1068,-374,27),(1114,-380,45),
  (1150,-379,60),(1195,-363,66),(1245,-330,60),(1300,-294,55),(1335,-276,63)]),
 'Bottom_Loop':('x',[(241,1684,34),(305,1688,23),(382,1691,54),(481,1683,86),
  (547,1682,94),(680,1702,91),(769,1720,90),(867,1760,106),(949,1775,93),(991,1780,89)]),
 'Wisp':('x',[(1300,1841,82),(1372,1854,80),(1433,1844,68),(1506,1804,61),(1545,1789,44)])}
SPACING=3.
def to_xy(ax,u,v):
 if ax=='x':return u,v
 if ax=='y':return v,u
 return u+v,u-v
def stations(name):
 ax,table=STATIONS[name]
 t=np.array(table)
 a=np.linspace(t[0,0],t[-1,0],int(round((t[-1,0]-t[0,0])/SPACING))+1)
 b,w=PchipInterpolator(t[:,0],t[:,1:],axis=0)(a).T
 return ax,a,b,w
def guide_map(name):
 axis,a,b,w=stations(name)
 h=186 if name in ('High_Fly','Gather') else 115
 search=np.arange(-h,h+1,dtype='float32')
 U=np.broadcast_to(a[:,None],(len(a),len(search)))
 V=b[:,None]+search[None]
 x,y=to_xy(axis,U,V)
 return x.astype('float32'),y.astype('float32'),U,V,w
def alpha(n):
 # Soft, partially transparent pixels are retained to locate the vectors
 # between pixel centres. Use the local full-colour neighbour as the endpoint.
 a=paper().astype(np.int16)-src(n).astype(np.int16)
 heat=a[:,:,0].astype('float32')+.41*a[:,:,1].astype('float32')
 light=unit((heat-8.)/185.)
 weight=c.dilate(light,c.getStructuringElement(c.MORPH_ELLIPSE,(7,7)))
 return unit((light-.024)/np.maximum(weight-.021,.65))
def measure(n,name,field,maps):
 x,y,U,V,w=maps
 Y=y-float(offset(n))
 look=c.remap(field,x,Y,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT,borderValue=-2.)
 valid=(look>=0.)
 high=look>.51
 ind=np.column_stack([np.arange(len(U)),np.sum(high,axis=1)])
 out=np.full((len(U),2),np.nan)
 # Interpolate the two crossings of the opacity profile at every station.
 # If the profile is clipped by an aperture, the unobserved edge is carried
 # from the nearest complete exposure.
 for i in np.flatnonzero(ind[:,1]>0):
  rising=np.diff(np.r_[0,high[i].astype(np.int8),0])
  seg=np.column_stack((np.where(rising==1)[0],np.where(rising==-1)[0]))
  m0=seg.mean(1)
  d=np.abs(m0-(len(V[i])-1)*.5)
  ix0=np.argmin(d+.24*abs(np.diff(seg,axis=1)[:,0]-w[i]))
  if d[ix0]>max(174. if name in ("Gather","High_Fly") else 97.,.83*w[i]):continue
  lo,hi=seg[ix0]
  if hi-lo>max(3.*w[i]+43.,216.):continue
  for side,k in enumerate((lo,hi)):
   if k<1 or k>=len(look[i]) or not (valid[i,k-1] and valid[i,k]):continue
   d0=look[i,k-1]
   fx=(.5-d0)/(look[i,k]-d0)
   out[i,side]=V[i,k-1]+fx
 return out
def capture(frames):
 maps={k:guide_map(k) for k in STATIONS}
 sample={k:[] for k in STATIONS}
 for n in frames:
  value=alpha(n)
  for name,v in maps.items():
   item=measure(n,name,value,v)
   sample[name].append(item)
  if n%10==0:print('rails',n,flush=True)
 np.savez(Q/'measurements.npz',**{k:np.array(v) for k,v in sample.items()},time=np.array(frames))
def filtered(frames,t,name):
 # Stabilise unsupported folds by carrying the internal tangent. Do not
 # average two sides of a twist through a crossing.
 ax,u,v,w=stations(name)
 N,M,_=t.shape
 data=t.copy()
 if ax in ("x","u"):
  y_world=(data if ax=="x" else u[None,:,None]-data)
  y_gate=y_world-np.array([offset(n) for n in frames])[:,None,None]
  data[(y_gate<4.8)|(y_gate>810.1)]=np.nan
  if name=="Gather":
   # Reject the returning diagonal from the other strand below the crossing.
   data[(u[None,:,None]<786.)&(y_world>1302.)]=np.nan
 # Remove single implausible observations and short breaks in the edge.
 for i in range(N):
  for j in range(2):
   a=data[i,:,j]
   ix=np.flatnonzero(np.isfinite(a))
   if len(ix)<4:continue
   b=np.interp(np.arange(M),ix,a[ix])
   ref=median_filter(b,5,mode='nearest')
   a[abs(a-ref)>7.5]=np.nan
 # Fill absent stations over time; their final form is used beyond the gate only.
 for j in range(2):
  for i in range(M):
   y=data[:,i,j]
   ix=np.flatnonzero(np.isfinite(y))
   if not len(ix):
    y[:]=v[i]+(1. if j else -1.)*w[i]*.5
   else:y[:]=np.interp(frames,frames[ix],y[ix])
  # A polynomial curve through the drawings retains thin local tapers.
  b=data[:,:,j]
  base=median_filter(b,(3,3),mode='nearest')
  y=np.where(abs(b-base)>4.,base,b)
  data[:,:,j]=gaussian_filter(y,(.83,.56),mode='nearest')
 return data
def bake():
 a=np.load(Q/'measurements.npz')
 frames=a['time']
 result={'time':frames,'offset':np.array([offset(f) for f in frames])}
 for name in STATIONS:
  ax,u,v,w=stations(name)
  t=a[name]
  b=filtered(frames,t,name)
  # At a turn of the strip a very small opening is preferable to an inversion.
  b[:,:,1]=np.maximum(b[:,:,0]+.72,b[:,:,1])
  f,g=to_xy(ax,np.broadcast_to(u[None,:,None],b.shape),b)
  points=np.stack([f,g],3).astype('float32')
  result[name]=points
  d=np.linalg.norm(np.diff(points,axis=1),axis=3)
  active=np.abs(points[:,1:,:,1]-result['offset'][:,None,None]-408.)<401.
  print(name,points.shape,'edge delta',np.round(np.percentile(d[active],[50,90,99.5,100]),2),'missing',np.sum(np.isnan(t).all(0)),flush=True)
 np.savez(D/'rails.npz',**result)
def test():
 r=np.load(D/'rails.npz')
 for n in [2691,2723,2744,2766,2789,2815,2836,2862]:
  im=src(n).copy()
  j=int(np.where(r['time']==n)[0][0])
  for name in STATIONS:
   v=r[name][j]-np.array([0.,offset(n)])
   for side in (0,1):
    c.polylines(im,[np.rint(v[:,side]).astype('int32')],False,[(69,251,31),(250,116,3)][side],2,c.LINE_AA)
   for k,(a,b) in enumerate(v):
    if not k%7:c.line(im,tuple(np.rint(a).astype('int32')),tuple(np.rint(b).astype('int32')),(205,105,92),1,c.LINE_AA)
  save(Q/f'span_{n}.jpg',fit(im,.59))
if __name__=='__main__':
 if len(sys.argv)==1:capture([n for n in range(2690,2870) if step(n)!=step(n-1)])
 bake();test()
