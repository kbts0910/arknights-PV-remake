"""Time-correspondent dark flecks on the illuminated sky.

Match compact ink marks as they pass each other. Dark ridge fragments and
standing compression specks have no west-to-east trajectory. Curves retain
the measurements at every exposure, with gaps marked and searchable.
"""
from cinders import *
@functools.lru_cache(1)
def lighting():return Scene([D/'haze/layers.json',D/'orbs/layers.json'],0,1080)
@functools.lru_cache(2)
def plates(part):return np.load(R/(part+'.npy'),mmap_mode='r')
@functools.lru_cache(1)
def proto():
 return dict(data()) if not (HAZE/'layers.json').exists() else {}
def paper(part,n):
 canvas=plates(part)[n-SCENERY].copy()
 l,t,r,b=AIR if part=='air' else STRIP
 if proto():
  i=n-SCENERY
  for key,p,x,y in panels(n,proto()['delta'][i].astype('float32'),proto()['density'][i].astype('float32')):
   draw(canvas,p,[x-l,y-256.-t,4.,1.,0.],0)
  return canvas
 for obj,p in lighting().byframe[n]:
  if obj['name']=='Dusk':continue
  draw(canvas,textures.get(obj['file']),[p[0]-l,p[1]-t,*p[2:]],0)
 return canvas
def next_mark(a,n):
 t,x,y,_,_,_,d,i=a[-1]
 dt=n-t
 vx,vy=2.32,-.108
 if len(a)>1:
  u,p,q=a[max(0,len(a)-7)][:3]
  k=min(.89,(t-u)*.21)
  vx=(1.-k)*vx+k*np.clip((x-p)/(t-u),1.37,3.45)
  vy=(1.-k)*vy+k*np.clip((y-q)/(t-u),-.61,.61)
 return x+vx*dt,y+vy*dt,dt,d,i
def trace_marks(a):
 tracks=[]
 for n in range(SCENERY,5610):
  hits=a[a[:,0]==n]
  if len(hits)==0:continue
  x,y,d,i=hits[:,[1,2,6,7]].T
  free=np.ones(len(hits),bool)
  live=[group for group in tracks if n-group[-1][0]<=(12 if len(group)>3 else 4)]
  if len(live):
   px,py,dt,pd,pi=np.array([next_mark(group,n) for group in live])[:,:,None].transpose(1,0,2)
   weight=np.hypot((px-x)/(3.75+dt*.55),(py-y)/(2.95+dt*.37))
   weight+=.075*np.abs(np.log(pd/d))+.045*np.abs(np.log(pi/i))+.035*dt
   # A fully unmatched assignment always stays available at a unit cost.
   rows,cols=linear_sum_assignment(np.hstack([weight,np.ones((len(live),len(live)))]))
   for j,k in zip(rows,cols):
    if k>=len(hits):continue
    live[j].append(hits[k])
    free[k]=False
  tracks.extend([hit] for hit in hits[free])
 good=[];rem=[]
 for t in tracks:
  p=np.array(t)
  n,x,y,w,h,v,d,i=p.T
  if len(p)>1:motion=(x[-1]-x[0])/(n[-1]-n[0])
  else:motion=0.
  if (len(p)>2 and 1.<motion<4.5) or (len(p)==2 and .48<motion<4.2 and d.max()>16.):
   good.append(p)
  else:rem.extend(p)
 return good,np.array(rem)
def check_tracks(good,rem):
 print(len(good),len(rem),'max retained',max([len(q) for q in good]))
 for k,p in enumerate(good):
  if len(p)<7:continue
  n,x,y,w,h,v,d,i=p.T
  print('%02d %d-%d %d (%d,%d) -> (%d,%d) peak %d, gap %d'%(k,n[0],n[-1],len(p),x[0],y[0],x[-1],y[-1],d.max(),np.diff(n).max()))
 print('rem high',len(rem[rem[:,6]>25]),rem[rem[:,6]>25][:28].round(1))

# Group tracks into three collections while retaining every original tip as
# an individually addressable atlas entry. Tracks occasionally join when
# marks cross. One image per group per exposure keeps the timeline usable.
COLS=48
ROWSIZE=36
GROUPS=('High','Middle','Low')
MEDALLION=D/'FlightAtlas.png'
ROSTER=D/'flight.json'
def register_tracks():
 good,rem=trace_marks(np.loadtxt(R/'flight_points.csv',delimiter=','))
 # A handful of separated wings become visible on just one exposure.
 # Do not reintroduce pieces of the ridge at the bottom of the disc.
 for a in rem:
  n,x,y,w,h,v,d,i=a
  if (d>=24. or (d>16. and v>=8. and h>1.)) and y<min(skyline('LowPass',x),skyline('EastRidge',x))-6.:
   good.append(a[None])
 chart={};agenda={}
 for idx,row in enumerate(good):
  y=np.median(row[:,2])
  group=0 if y<611. else 1 if y<635. else 2
  name='Stroke%03d'%idx
  chart[name]=dict(group=GROUPS[group],offset=[0.,0.],opacity=1.,exposures=[])
  for n in range(int(row[0,0]),int(row[-1,0])+1):
   hit=row[row[:,0]==n]
   if len(hit):_,x,y,w,h,_,d,i=hit[0]
   else:
    x,y,w,h=[np.interp(n,row[:,0],row[:,j]) for j in (1,2,3,4)]
    w,h=min(w,7.),min(h,4.)
   agenda.setdefault(n,[]).append((idx,name,x,y,w,h,bool(len(hit))))
 return chart,agenda
def paint(n,points):
 front,raw,du,a=read_marks(n)
 back=paper('air',n)[Y0-AIR[1]:Y1-AIR[1],X0-AIR[0]:X1-AIR[0]].astype('float32')
 # A moving shadow in front of the sun attenuates both the red and green
 # channel. Their mix remains stable in the brightest flares.
 d=back-front
 deficit=d[:,:,1]*.42+d[:,:,2]*.58
 owner=np.full(raw.shape,-1,'int32');gate=np.zeros_like(raw)
 picked=[]
 for idx,name,x,y,w,h,exact in points:
  u=x-X0;v=y-Y0
  left=max(0,int(u)-17);right=min(raw.shape[1],int(u)+18)
  top=max(0,int(v)-14);bottom=min(raw.shape[0],int(v)+15)
  rect=np.s_[top:bottom,left:right]
  gy,gx=np.indices(raw[rect].shape,dtype='float32')
  dist=np.hypot((gx+left-u)/max(2.,w*.68+1.),(gy+top-v)/max(2.,h*.7+1.))
  if exact:trust=fade(dist,.92+1.05,.67)
  else:trust=fade(dist,1.7,.49)*.78
  trust*=fade(raw[rect],.8*a,5.6*a)*fade(deficit[rect],1.25*a,5.25*a)
  trust*=MASK[rect]
  if not exact and (trust*du[rect]).max()<2.6*a:continue
  changed=(trust>gate[rect])&(trust>.015)
  gate[rect][changed]=trust[changed];owner[rect][changed]=idx
  picked.append((idx,name,x,y,rect,exact))
 # Solve true source-over alpha, avoiding an attached sky rectangle.
 source=front.astype('float32')
 for idx,name,x,y,rect,exact in picked:
  g=gate[rect]*(owner[rect]==idx)
  delta=d[rect]
  alpha=np.maximum(np.max(np.maximum(delta/(.15+back[rect]),-delta/(255.15-back[rect])),2),unit(deficit[rect]/np.interp(n,[5377,5569,5589,5605],[95.,85.,61.,28.])))
  pic=restore(source[rect],back[rect],g,alpha,pad=1)
  if pic[:,:,3].max()<6:continue
  u,v,r,b=bbox(pic[:,:,3],1)
  yield name,x,y,X0+rect[1].start+u,Y0+rect[0].start+v,pic[v:b,u:r],exact
def archive_ink():
 chart,agenda=register_tracks()
 data=[];sizes=[]
 t=time.monotonic()
 for n in sorted(agenda):
  for name,x,y,l,v,pic,exact in paint(n,agenda[n]):
   h,w=pic.shape[:2]
   chart[name]['exposures'].append([n,round(x,4),round(y,4),round(l-x,4),round(v-y,4),len(data),w,h,int(exact)])
   data.append(pic);sizes.append((h,w))
  if n%24==1:print(n,len(data),round(time.monotonic()-t,1),flush=True)
 assert max(np.max(sizes,axis=0))<ROWSIZE
 atlas=np.zeros((ROWSIZE*((len(data)+COLS-1)//COLS),ROWSIZE*COLS,4),'uint8')
 for i,pic in enumerate(data):
  v,u=divmod(i,COLS);v*=ROWSIZE;u*=ROWSIZE
  h,w=pic.shape[:2]
  atlas[v:v+h,u:u+w]=pic
 save(MEDALLION,atlas)
 catalogue=dict(id=MEDALLION.name,cols=COLS,stride=ROWSIZE,fields=['n','x','y','left','top','index','w','h','detected'],strokes={k:q for k,q in chart.items() if len(q['exposures'])})
 ROSTER.write_text(json.dumps(catalogue,ensure_ascii=False),encoding='utf8')
 print('Atlas',len(catalogue['strokes']),'tracks',len(data),'images',flush=True)
def batch(table,ink):
 width=table['cols'];stride=table['stride']
 strokes={};trace=np.zeros((1000,1600,3),'uint8')
 for key,row in table['strokes'].items():
  group=row['group'];dx,dy=row['offset'];power=row['opacity']
  if power<=0.:continue
  color=[(143,196,252),(126,139,235),(188,118,163)][GROUPS.index(group)]
  path=[]
  for n,x,y,l,t,m,w,h,ok in row['exposures']:
   j,i=divmod(m,width);j*=stride;i*=stride
   p=ink[j:j+h,i:i+w]
   strokes.setdefault((n,group),[]).append((x+l+dx,y+t+dy,p,power))
   path.append((round((x+dx-1080.)*2.13),round((y+dy-510.)*4.7)))
  if len(path)>1:c.polylines(trace,[np.int32(path)],False,color,1,c.LINE_AA)
 save(R/'Flight.jpg',trace)
 for (n,group),bits in sorted(strokes.items()):
  x0=int(np.floor(min(x for x,y,p,o in bits)))-1
  y0=int(np.floor(min(y for x,y,p,o in bits)))-1
  x1=int(np.ceil(max(x+p.shape[1] for x,y,p,o in bits)))+1
  y1=int(np.ceil(max(y+p.shape[0] for x,y,p,o in bits)))+1
  composed=np.zeros((y1-y0,x1-x0,4),'float32')
  for x,y,p,opacity0 in bits:
   rgb=p[:,:,:3].astype('float32')
   a=p[:,:,3:].astype('float32')*(opacity0/255.)
   e=np.dstack([rgb*a,a])
   if abs(x-round(x))+abs(y-round(y))>.0003:
    e=c.warpAffine(e,np.float32([[1,0,x-round(x)],[0,1,y-round(y)]]),(p.shape[1],p.shape[0]))
   i,j=round(x)-x0,round(y)-y0
   field=composed[j:j+p.shape[0],i:i+p.shape[1]]
   field[:]=e+field*(1.-e[:,:,3:])
  pic=u8(np.dstack((composed[:,:,:3]/np.maximum(.001,composed[:,:,3:]),composed[:,:,3:]*255.)))
  yield n,group,x0,y0,pic
def mount_ink():
 st=stack(AINK)
 table=json.loads(ROSTER.read_text(encoding='utf8'))
 ink=read(D/table['id'])
 for n,group,l,t,pic in batch(table,ink):
  st.still('Flight'+group+'_'+str(n),pic,24.2+.2*GROUPS.index(group),n,n,l,t)
 st.dump()
 print('Assembled',len(st.layers),'moving cel groups',flush=True)
if __name__=='__main__':
 if 'edit' not in sys.argv:archive_ink()
 mount_ink()
