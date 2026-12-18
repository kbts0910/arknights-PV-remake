"""Cut and turn the ten relief volumes of the traveller in the 4968 view.
Measured scale is an assumption. The inverse depth of the boot sole is one.
Each volume has a curved profile and an explicitly sewn edge."""
from .forms import *
from scipy.spatial import Delaunay
from scipy.ndimage import distance_transform_edt
MODEL=D/'model';MODEL.mkdir(exist_ok=True)
# Centre at cross-section, thickness, fraction of person height affected by twist.
PIECES={
 'PaleLeg':(-.004,.043,.013),'BoundLeg':(.015,.044,-.02),
 'RidingBoot':(-.012,.080,.02),'Sleeve':(.053,.062,.025),
 'Blade':(.074,.024,-.175),'Wing':(-.017,.042,-.161),
 'Coat':(-.114,.092,.079),'Tail':(-.157,.020,.011),
 'Collar':(-.175,.038,.0),'Crown':(-.098,.095,-.018)}
def edge(v,space=1.6):
 parts=[]
 for start,end in zip(v,np.roll(v,-1,axis=0)):
  count=max(1,int(np.ceil(np.linalg.norm(start-end)/space)))
  parts.extend(np.linspace(start,end,count,endpoint=False))
 return np.array(parts)
def panel(label,shade):
 v=vertices(label)
 contour=edge(v,1.06)
 # The outline is the exact profile in front view. Add real thickness in
 # metres with a smooth falloff to the sewn perimeter of the two shells.
 i=4
 stamp=np.zeros((i*H,i*W),'uint8')
 c.fillPoly(stamp,[np.int32(v*i+.5)],1)
 dist=distance_transform_edt(stamp)/i
 yy,xx=np.where(dist[::6,::6]>1.05)
 inner=np.column_stack([xx,yy])*6./i
 if len(inner):
  inner+=np.random.default_rng(len(label)+123).normal(0,.044,inner.shape)
 import shapely
 polygon=shapely.Polygon(v)
 inner=inner[shapely.contains_xy(polygon,inner[:,0],inner[:,1])]
 # Force all boundary segments to participate in the triangulation. A
 # midpoint split makes progress on every segment across a narrow concavity.
 for iteration in range(20):
  pts=np.vstack([contour,inner])
  triangles=Delaunay(pts).simplices.astype('int32')
  edges=np.concatenate([triangles[:,[j,(j+1)%3]] for j in range(3)])
  ed=set(tuple(k) for k in np.sort(edges,axis=1).tolist())
  missing=[j for j in range(len(contour)) if tuple(sorted([j,(j+1)%len(contour)])) not in ed]
  if not missing:break
  contour=np.insert(contour,np.array(missing)+1,(contour[missing]+np.roll(contour,-1,axis=0)[missing])*.5,axis=0)
 else:raise RuntimeError((label,missing))
 index=np.rint(i*pts).astype(int)
 z=dist[index[:,1],index[:,0]]
 z[:len(contour)]=0.
 centres=pts[triangles].mean(1)
 triangles=triangles[shapely.contains_xy(polygon.buffer(-1.e-6),centres[:,0],centres[:,1])]
 # Preserve an actual turned edge, even at the sharpest tips of the crown.
 count=len(pts)
 links=np.arange(len(contour))
 l2=np.roll(links,-1)
 if not polygon.exterior.is_ccw:links,l2=l2,links
 flange=np.vstack([np.c_[links,l2,links+count],np.c_[l2,l2+count,links+count]])
 two=np.vstack([triangles[:,::-1],triangles+count,flange]).astype('int32')
 pairs=np.vstack([two[:,[j,(j+1)%3]] for j in range(3)])
 edges,degree=np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
 assert np.all(degree==2) and len(np.unique(pairs,axis=0))==len(pairs),(label,np.unique(degree,return_counts=True))
 assert 2*count-len(edges)+len(two)==2,label
 offset,radius,twist=PIECES[label]
 depth=.045+.955*np.sqrt(unit(z/max(2.,.83*np.percentile(z,93))))
 x,y=pts.T
 bias=offset+twist*((x-x.mean())/(np.ptp(x)+.4))
 if label in ('RidingBoot','BoundLeg','PaleLeg'):bias+=.01*np.sin(y/11.)
 if label=='Coat':
  bias+=.026*np.sin((x-2.)*.185)*ease(y,88.,173.)
  bias+=.019*np.cos((x-11.)*.088+y*.025)
 if label=='Crown':bias+=.013*np.sin(.15*x)
 front=RANGE+bias-radius*depth
 behind=RANGE+bias+radius*depth
 Y=np.r_[front,behind]
 X=np.tile(x,2);Z=np.tile(y,2)
 absolute=np.stack(xyz(OX+X,OY+Z,RANGE/Y),axis=1)
 if label=='RidingBoot':
  absolute[:,2]=np.maximum(0.,absolute[:,2])
 uv=np.column_stack([(X+.5)/W,1.-(Z+.5)/H])
 extra={}
 if label=='Tail':
  weight=ease(Z,161.,199.)*ease(X,52.,65.)
  dx=9.55*weight-1.82*ease(X,63.,50.)*ease(Z,147.,175.)
  d=np.copy(absolute)
  d[:,0]+=dx*Y/F
  d[:,1]+=.043*weight**1.3
  d[:,2]-=.235*dx*Y/F
  extra['wind']=d.astype('float32')
 np.savez_compressed(MODEL/f'{label}.npz',v=absolute.astype('float32'),uv=uv.astype('float32'),tri=two,**extra)
 save(MODEL/(label+'.png'),u8(shade))
 print(label,len(pts),len(two),np.ptp(absolute,axis=0).round(3),flush=True)
def threads():
 # Three-dimensional variable width band. Gaps are intentional. Width derives
 # from the fitted stroke integral perpendicular to its direction of travel.
 d=np.load(D/'trails.npz')
 frames=d['frames'];lines=d['y']
 lookup={o['keys'][0][0]:o for o in json.loads((D/'fibre.json').read_text())['layers'] if o['name'].startswith('Trailer_')}
 mesh=[];dims=[]
 x=np.arange(131,236)
 for n,path in zip(frames,lines):
  obs=np.zeros((H,W),'float32')
  if n in lookup:
   o=lookup[n];tmp=read(ROOT/o['file'])[:,:,3].astype('float32')/255.
   l,t=o['pin']
   obs[t:t+tmp.shape[0],l:l+tmp.shape[1]]=tmp
  power=obs[:,x].sum(0)
  centres=(obs[:,x]*np.arange(H)[:,None]).sum(0)/(power+.0001)
  use=ease(power,.045,.33)
  y=gaussian_filter1d((1.-use)*path[x]+use*centres,.64)
  width=gaussian_filter1d(power,.53)
  wave=2.*np.pi*((n-4905)/99.-(x-131)/142.)
  span=ease(x,130.,180.)
  center=RANGE-.216+span*(.035+.071*np.sin(wave))
  twist=.9*np.sin(.061*x+wave)
  rows=[]
  for a in [-.58,.58]:
   depth=center+a*.017*np.sin(twist)
   rows.append(np.column_stack(xyz(OX+x,OY+y+a*width,RANGE/depth)))
  mesh.append(np.vstack(rows))
  dims.append([n,tip(n)/9.55])
 count=len(x)
 quads=np.array([[i,i+count,i+count+1,i+1] for i in range(count-1)],'int32')
 np.savez_compressed(MODEL/'Silk.npz',frames=frames,motion=np.asarray(mesh,'float32'),quad=quads,wind=np.asarray(dims))
def build():
 pieces=strokes()
 for name in PIECES:panel(name,pieces[name][0])
 threads()
if __name__=='__main__':build()
