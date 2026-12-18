"""Portable orthographic exposure sheets for Blender 5.3.
Run from the project with blender -b --factory-startup -P Studio/build.py -- S02 [test frames]."""
import bpy, json, math, sys, time
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARGS=sys.argv[sys.argv.index('--')+1:]
key=ARGS[0]
def config(key):
 if key=='S02':
  return dict(title='II · Flight and paper',start=500,stop=1097,preview=812,
   layers=[('01 · Wind','S02/cape/layers.json',''),
   ('04 · Scroll','S02/verse/scenery.json',''),('05 · Spindrift','S02/verse/effects.json',''),('06 · Engraving','S02/verse/lyrics.json',''),('06 · Engraving','S02/verse/impressions.json',''),('05 · Spindrift','S02/verse/mist.json',''),
   ('02 · Birds','S02/raven/layers.json','burn'),('03 · Fire','S02/optics/layers.json','')],
   cues={500:'The turn',565:'Blank paper',605:'Mist',627:'Aperture',639:'Flock',670:'Title',746:'First ember',808:'Red strand',840:'Procession',865:'Spirits',929:'Strength',997:'Shadows',1048:'The fight'})
 if key=='S03':
  return dict(title='III · A field of crosses',start=1097,stop=1327,preview=1194,
   layers=[('02 · Graves','S03/graves/layers.json',''),('03 · Flag','S03/flag/layers.json',''),
   ('01 · Previous drawing','S02/verse/scenery.json','wipe'),('01 · Previous drawing','S02/verse/effects.json','wipe'),('01 · Previous drawing','S02/verse/lyrics.json','wipe'),('01 · Previous drawing','S02/verse/impressions.json','wipe'),('01 · Previous drawing','S02/verse/mist.json','wipe'),
   ('04 · Slate','S03/cross/refined/layers.json','')],
   cues={1097:'Dry brush',1119:'Flag',1141:'Falling',1190:'Crosses',1217:'Defocus',1222:'Banner',1240:'Nothing',1295:'Life',1315:'Red'})
 if len(key)>3:
  return json.loads((ROOT/key[:3]/('edit_'+key[3:]+'.json')).read_text(encoding='utf-8-sig'))
 return json.loads((ROOT/key/'edit.json').read_text(encoding='utf-8-sig'))
C=config(key)
start=C['start'];end=C['stop']-1
folder=ROOT/key[:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name=C['title']
sc.frame_start=start;sc.frame_end=end
r=sc.render
r.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False
sc.cycles.use_animated_seed=False
sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=128
sc.cycles.pixel_filter_type='BOX'
r.threads_mode='FIXED';r.threads=6
r.resolution_percentage=100;r.resolution_x=1920;r.resolution_y=1080
r.fps=25;r.fps_base=1.;r.film_transparent=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.filepath='//renders/'+key+'_'
r.dither_intensity=0
sc.view_settings.view_transform='Raw'
sc.view_settings.look='None'
sc.world=bpy.data.worlds.new('Studio · Black')
sc.world.color=(0,0,0)
bpy.context.preferences.filepaths.save_version=0
def linear(obj):
 data=obj.animation_data
 if data is None or not data.action:return
 for la in data.action.layers:
  for st in la.strips:
   store=st.channelbag(data.action_slot)
   if store is not None:
    for curve in store.fcurves:
     for k in curve.keyframe_points:k.interpolation='LINEAR'
bins={}
def collection(label):
 if label not in bins:
  a=bpy.data.collections.new(label)
  (sc.collection if '/' not in label else collection(label.rsplit('/',1)[0])).children.link(a)
  bins[label]=a
 return bins[label]
rig=collection('00 · Lens and aperture')
lens=bpy.data.cameras.new('100 pixels per Blender unit')
lens.type='ORTHO';lens.ortho_scale=19.2;lens.clip_end=500;lens.passepartout_alpha=1
cam=bpy.data.objects.new('Camera 1920 × 1080',lens)
cam.location=(0,0,44);rig.objects.link(cam);sc.camera=cam
def plane(label,where,w,h,z):
 me=bpy.data.meshes.new(label)
 me.from_pydata([(0,0,0),(0,-h/100,0),(w/100,-h/100,0),(w/100,0,0)],[],[(0,1,2,3)])
 u=me.uv_layers.new(name='Pigment UV')
 for a,xy in zip(u.data,[(0,1),(0,0),(1,0),(1,1)]):a.uv=xy
 me.update()
 ob=bpy.data.objects.new(label,me);ob.location.z=z;where.objects.link(ob)
 return ob
def emission(label):
 mat=bpy.data.materials.new(label)
 if not mat.use_nodes:mat.use_nodes=True
 tree=mat.node_tree;tree.nodes.clear()
 out=tree.nodes.new('ShaderNodeOutputMaterial');out.location=(915,180)
 em=tree.nodes.new('ShaderNodeEmission');em.location=(445,214)
 return mat,tree,out,em
black,tree,out,em=emission('Optical black')
em.inputs[0].default_value=(0,0,0,1)
tree.links.new(em.outputs[0],out.inputs[0]);black.diffuse_color=(0,0,0,1)
def matte():
 p=plane('Backing',rig,1920,1080,-16);p.data.materials.append(black);p.location.xy=(-9.6,5.4);p.hide_select=True
 if key not in ('S02','S03') and 'aperture' not in C:return
 strips=[[start,132,947],[end,132,947]]
 if key=='S02':
  m=np.loadtxt(ROOT/'S02/raven/review/aperture.csv',delimiter=',',dtype=int)
  strips=[[start,256,815]]+[list(map(int,v)) for v in m if 609<=v[0]<=754]+[[end,132,947]]
 if 'aperture' in C:strips=C['aperture']
 for j,name in enumerate(['Top matte','Bottom matte']):
  p=plane(name,rig,1920,1080,16);p.data.materials.append(black);p.hide_select=True
  for n,a,b in strips:
   p.location.xy=(-9.6,(540-(a-1080 if j==0 else b+1))/100.)
   p.keyframe_insert(data_path='location',frame=n,group='Aperture')
  linear(p)
matte()
images={}
def image(path):
 path=str(path)
 if path in images:return images[path]
 img=bpy.data.images.load(str(ROOT/path),check_existing=True)
 img.alpha_mode='STRAIGHT'
 img.colorspace_settings.name='Non-Color'
 img.pack();images[path]=img
 return img
def node(tree,t,x,y):
 n=tree.nodes.new(t);n.location=(x,y)
 return n
def feed(tree,a,b):
 if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,b)
 else:b.default_value=a
def op(tree,fn,a,b,x,y):
 q=node(tree,'ShaderNodeMath',x,y);q.operation=fn
 feed(tree,a,q.inputs[0]);feed(tree,b,q.inputs[1])
 return q.outputs[0]
def vecop(tree,fn,a,b,x,y):
 q=node(tree,'ShaderNodeVectorMath',x,y);q.operation=fn
 feed(tree,a,q.inputs[0]);feed(tree,b,q.inputs[1])
 return q
def coordinates(tree,x=-1090):
 w=node(tree,'ShaderNodeTexCoord',x,165).outputs['Window']
 s=vecop(tree,'MULTIPLY',w,(1,1080/816,1),x+180,170)
 return vecop(tree,'ADD',s.outputs[0],(0,-132/816,0),x+350,170).outputs[0]
def lightmap(tree,path,uv,x,y,repeat=False):
 tex=node(tree,'ShaderNodeTexImage',x,y);tex.image=image(path)
 tex.extension='REPEAT' if repeat else 'EXTEND'
 tex.interpolation='Closest' if repeat else 'Linear'
 feed(tree,uv,tex.inputs['Vector'])
 return tex
gates={}
def gate(typ):
 if typ in gates:return gates[typ]
 t=bpy.data.node_groups.new('Burn timing' if typ=='burn' else 'Dry brush reveal','ShaderNodeTree')
 t.interface.new_socket(name='Coverage',in_out='OUTPUT',socket_type='NodeSocketFloat')
 endnode=node(t,'NodeGroupOutput',510,130)
 uv=coordinates(t)
 if typ=='burn':
  field=lightmap(t,'S02/verse/ignition.png',uv,-465,229)
  phase=node(t,'ShaderNodeValue',-371,-163);phase.label='Exposure · film frame'
  for n in range(744,846):
   k=n-1 if n in [757,782,806,831] else n
   phase.outputs[0].default_value=(k-740)*580/65535.
   phase.outputs[0].keyframe_insert(data_path='default_value',frame=n)
  m=op(t,'GREATER_THAN',field.outputs[0],phase.outputs[0],141,158)
 else:
  scale=vecop(t,'MULTIPLY',uv,(.25,.25,1),-499,200)
  motion=vecop(t,'ADD',scale.outputs[0],(0,0,0),-305,179)
  for n in range(1097,1111):
   row,col=divmod(max(0,n-1098),4)
   motion.inputs[1].default_value=(col*.25,(3-row)*.25,0)
   motion.inputs[1].keyframe_insert(data_path='default_value',frame=n)
  tile=lightmap(t,'S03/cross/refined/wipe_atlas.png',motion.outputs[0],-47,197)
  a=node(t,'ShaderNodeValue',-70,-164)
  for n,v in [(1097,0.),(1098,1.)]:
   a.outputs[0].default_value=v;a.outputs[0].keyframe_insert(data_path='default_value',frame=n)
  b=op(t,'MULTIPLY',tile.outputs[0],a.outputs[0],182,136)
  m=op(t,'SUBTRACT',1.,b,355,128)
 feed(t,m,endnode.inputs[0]);linear(t)
 gates[typ]=t
 return t
def surface(name,img,typ):
 mat,t,out,em=emission(name)
 tex=node(t,'ShaderNodeTexImage',-583,277);tex.image=img;tex.extension='CLIP';tex.interpolation='Linear'
 q=node(t,'ShaderNodeValue',-534,-155);q.name=q.label='Opacity'
 alpha=op(t,'MULTIPLY',tex.outputs['Alpha'],q.outputs[0],-202,-43)
 if typ:
  sub=node(t,'ShaderNodeGroup',-172,-288);sub.node_tree=gate(typ)
  alpha=op(t,'MULTIPLY',alpha,sub.outputs[0],66,-123)
 feed(t,tex.outputs[0],em.inputs[0])
 transparent=node(t,'ShaderNodeBsdfTransparent',438,371)
 mix=node(t,'ShaderNodeMixShader',705,187)
 feed(t,alpha,mix.inputs[0]);feed(t,transparent.outputs[0],mix.inputs[1])
 feed(t,em.outputs[0],mix.inputs[2]);feed(t,mix.outputs[0],out.inputs[0])
 t.nodes.active=tex
 return mat,q.outputs[0]
def mesh_cloth(ob):
 # Shape keys on an editable, regularly tessellated UV sheet.
 src=np.load(ROOT/'S02/optics/forward.npz')
 k,p=src['t'],src['p']
 ny,nx=p.shape[1:3]
 verts=[(19.2*i/(nx-1),-28.16*j/(ny-1),0.) for j in range(ny) for i in range(nx)]
 ii=[i*nx+j for i in range(ny-1) for j in range(nx-1)]
 faces=[(a,a+nx,a+nx+1,a+1) for a in ii]
 me=ob.data;me.clear_geometry();me.from_pydata(verts,[],faces);me.update()
 uv=me.uv_layers.active or me.uv_layers.new(name='Ribbon UV')
 for loop in me.loops:
  i=loop.vertex_index
  uv.data[loop.index].uv=((i%nx)/(nx-1),1-(i//nx)/(ny-1))
 ob.shape_key_add(name='Basis',from_mix=False)
 selected=[i for i,v in enumerate(k) if start-6<=v<=end+3 and (i%3==0 or v==k[-1])]
 if not selected:selected=[len(k)-1]
 for j,i in enumerate(selected):
  n=int(k[i]);shape=ob.shape_key_add(name=f'Drift {n}',from_mix=False)
  q=np.zeros((ny,nx,3),np.float32)
  q[:,:,0]=p[i,:,:,0]*.01;q[:,:,1]=p[i,:,:,1]*-.01
  shape.data.foreach_set('co',q.ravel())
  if j>0:
   shape.value=0.;shape.keyframe_insert(data_path='value',frame=int(k[selected[j-1]]))
  shape.value=1.;shape.keyframe_insert(data_path='value',frame=n)
  if j<len(selected)-1:
   shape.value=0.;shape.keyframe_insert(data_path='value',frame=int(k[selected[j+1]]))
 linear(me.shape_keys)

_displacements=None
def mesh_mural(ob,entry,w,h):
 global _displacements
 if entry['keys'][0][0]>=2316:return
 if _displacements is None:
  _displacements=np.load(ROOT/'S06/mural/mesh.npz')['uv']
 # Match the slowly moving canvas to the dense UV field. Invert the
 # backwards lookup in camera space, then move each vertex in local space.
 nx=1+max(3,math.ceil(w/34.));ny=1+max(3,math.ceil(h/34.))
 x,y=np.meshgrid(np.linspace(0,w,nx),np.linspace(0,h,ny))
 x=x.ravel();y=y.ravel()
 ij=[i*nx+j for i in range(ny-1) for j in range(nx-1)]
 faces=[(a,a+nx,a+nx+1,a+1) for a in ij]
 base=np.column_stack((x,-y,np.zeros_like(x)))*.01
 me=ob.data
 me.clear_geometry();me.from_pydata(base.tolist(),[],faces);me.update()
 uv=me.uv_layers.active or me.uv_layers.new(name='Paint UV')
 for j,loop in enumerate(me.loops):
  i=loop.vertex_index
  uv.data[j].uv=(x[i]/w,1.-y[i]/h)
 def lookup(field,a,b):
  s=np.clip(a*.05-.475,0.,94.999)
  t=np.clip(b*.05-.475,0.,52.999)
  l=s.astype(int);u=t.astype(int)
  fa=(s-l)[:,None];fb=(t-u)[:,None]
  return ((1.-fb)*((1.-fa)*field[u,l]+fa*field[u,l+1])+
          fb*((1.-fa)*field[u+1,l]+fa*field[u+1,l+1]))
 # Keep the first and last sample of each double exposure.
 keys=entry['keys']
 holds=(2149,2173,2198,2222,2247,2271,2295)
 pose=[p for i,p in enumerate(keys) if i%2==0 or i==len(keys)-1 or p[0] in holds or p[0]+1 in holds]
 ob.shape_key_add(name='Basis',from_mix=False)
 for j,row in enumerate(pose):
  n,x0,y0,s,opacity,*rot=row
  a=math.radians(rot[0] if rot else 0.)
  cc=math.cos(a);ss=math.sin(a)
  sx=(x*cc+y*ss)*s+x0
  sy=(-x*ss+y*cc)*s+y0+256.
  arr=_displacements[n-2147]
  dp=lookup(arr,sx,sy)
  dx,dy=lookup(arr,sx-dp[:,0],sy-dp[:,1]).T
  loc=base.copy()
  loc[:,0]-=(dx*cc-dy*ss)*.01/max(.001,s)
  loc[:,1]+=(dx*ss+dy*cc)*.01/max(.001,s)
  shape=ob.shape_key_add(name=f'Canvas {n}',from_mix=False)
  shape.data.foreach_set('co',loc.astype('float32').ravel())
  for k in (j-1,j,j+1):
   if k<0 or k>=len(pose):continue
   shape.value=float(k==j)
   shape.keyframe_insert(data_path='value',frame=pose[k][0])
 linear(me.shape_keys)

def mesh_valley(ob,entry):
 # Project the saved relief mesh. Vertex positions are measured in the
 # 816-high gate. A texel centre in the isolated painting is at (0.5,0.5)
 # in Blender and (0,0) in the compositor.
 with np.load(ROOT/entry['surface']) as field:
  uv=field['uv'];dates=field['frames'];view=field['views']
  if entry.get('relief')=='Snow':
   # The camera advances past the nearest strip of ice. Dividing by a
   # negative depth folds the strip back across the sky in an orthographic
   # projection. Stop those rays at a positive depth beyond the visible gate.
   points=field['vertices']
   lens=np.loadtxt(ROOT/'S14/sun/rig.csv',delimiter=',')
   f=2211.37884
   for j,n in enumerate(dates):
    row=lens[int(n)-4895]
    tilt=row[1]
    cs=1./math.sqrt(1.+(tilt/f)**2)
    sn=-tilt/f*cs
    dx=points[:,:,0];dy=points[:,:,1]-row[5];dz=row[6]-points[:,:,2]
    near=np.maximum(dy*cs+dz*sn,1.15)
    view[j,:,:,0]=960.+f*dx/near
    view[j,:,:,1]=408.+f*(dz*cs-dy*sn)/near
   assert np.all(view[:,1:,:,1]-view[:,:-1,:,1]>-2.) or np.all(np.where(view[:,:-1,:,1]<980.,view[:,1:,:,1]-view[:,:-1,:,1],0.)>-.02)
 ny,nx=uv.shape[:2]
 index=[i*nx+j for i in range(ny-1) for j in range(nx-1)]
 faces=[(a,a+nx,a+nx+1,a+1) for a in index]
 def coords(i):
  x,y=view[i].reshape(-1,2).T
  return np.column_stack(((x+.5)*.01,(-y-.5)*.01,np.zeros_like(x))).astype('float32')
 me=ob.data
 me.clear_geometry();me.from_pydata(coords(0).tolist(),[],faces);me.update()
 paint=me.uv_layers.active or me.uv_layers.new(name='Raking light')
 flat=uv.reshape(-1,2)
 for j,loop in enumerate(me.loops):paint.data[j].uv=flat[loop.vertex_index]
 # Adaptive temporal sampling. Bound the two-dimensional interpolation
 # error at measured vertices in the aperture to less than a tenth of a pixel.
 def refine(i,j):
  if j-i<=1:return []
  mid=np.arange(i+1,j)
  t=((mid-i)/float(j-i)).astype('float32')[:,None,None,None]
  image=view[i]+(view[j]-view[i])*t
  ok=(image[:,:,:,0]>-64)&(image[:,:,:,0]<1984)&(image[:,:,:,1]>-92)&(image[:,:,:,1]<909)
  residual=(np.abs(image-view[mid])*ok[...,None]).max(axis=(1,2,3))
  k=int(np.argmax(residual))
  if residual[k]<.083:return []
  n=int(mid[k])
  return refine(i,n)+[n]+refine(n,j)
 pose=[0]+refine(0,len(dates)-1)+[len(dates)-1]
 ob.shape_key_add(name='Basis',from_mix=False)
 for j,i in enumerate(pose):
  sh=ob.shape_key_add(name='F'+str(dates[i]),from_mix=False)
  sh.data.foreach_set('co',coords(i).ravel())
  for k in (j-1,j,j+1):
   if not 0<=k<len(pose):continue
   sh.value=float(k==j)
   sh.keyframe_insert(data_path='value',frame=int(dates[pose[k]]))
 ob['Projection']='S14/Valley.blend'
 ob['Relief']=entry['relief']
 linear(me.shape_keys)

def watch(ob,beg,stop):
 for n,hide in ((beg-1,True),(beg,False),(stop+1,True)):
  ob.hide_render=ob.hide_viewport=hide
  for path in ('hide_render','hide_viewport'):ob.keyframe_insert(data_path=path,frame=n,group='Exposure')
def dust(z):
 times=np.load(ROOT/'S02/optics/mass_times.npy')
 for j,(label,tone,which,scale) in enumerate((('Carbon',.056,2,.552),('Glimmer',.86,1,.602))):
  ob=plane(label,collection('07 · Air'),1920,816,z+.0001*j)
  ob.location.xy=(-9.6,4.08)
  mat,t,out,em=emission(label)
  ob.data.materials.append(mat)
  em.inputs[0].default_value=(tone,tone,tone,1.)
  uv=coordinates(t,-1670)
  b=vecop(t,'MULTIPLY',uv,(80/(20*82),34/(16*36),1),-1022,130)
  d=vecop(t,'ADD',b.outputs[0],(0,0,0),-833,178)
  u=vecop(t,'ADD',uv,(0,0,0),-820,-220)
  for i,n in enumerate(times):
   row,col=divmod(i,20)
   d.inputs[1].default_value=((col*82+1)/(20*82),((15-row)*36+1)/(16*36),0)
   d.inputs[1].keyframe_insert(data_path='default_value',frame=int(n))
   u.inputs[1].default_value=((i*81+j*17)%1920/1920,(i*51+j*48)%816/816,0)
   u.inputs[1].keyframe_insert(data_path='default_value',frame=int(n))
  dens=lightmap(t,'S02/optics/grain_mass.png',d.outputs[0],-580,137)
  rng=lightmap(t,'S02/optics/random.png',u.outputs[0],-573,-229,True)
  sep=node(t,'ShaderNodeSeparateColor',-285,104);feed(t,dens.outputs[0],sep.inputs[0])
  power=op(t,'MULTIPLY',sep.outputs[which],scale,-105,124)
  alpha=op(t,'LESS_THAN',rng.outputs[0],power,87,-60)
  alpha=op(t,'MULTIPLY',alpha,.81,261,30)
  transparent=node(t,'ShaderNodeBsdfTransparent',443,367)
  mix=node(t,'ShaderNodeMixShader',685,228)
  for a,o in enumerate((alpha,transparent.outputs[0],em.outputs[0])):feed(t,o,mix.inputs[a])
  feed(t,mix.outputs[0],out.inputs[0])
  watch(ob,811,end)
  # Hold the tile on duplicate exposures.
  for la in t.animation_data.action.layers:
   for st in la.strips:
    curves=st.channelbag(t.animation_data.action_slot)
    if curves:
     for fc in curves.fcurves:
      for k in fc.keyframe_points:k.interpolation='CONSTANT'
def animate(entry,binname,mode,z,num):
 name=entry['name'];keys=entry['keys']
 if not keys or keys[0][0]>end or keys[-1][0]<start:return
 f,l=keys[0][0],keys[-1][0]
 if mode=='wipe':l=min(l,1110)
 if mode=='burn':l=min(l,844)
 if f>l:return
 prefix=name.split('_')[0]
 label=binname+'/'+prefix if prefix and sum(c.isdigit() for c in prefix)<=3 else binname
 img=image(entry['file'])
 ob=plane(f'{num:04d} · {name}',collection(label),*img.size,z)
 ob['Painting']=entry['file'];ob['In']=f;ob['Out']=l;ob['Depth']=float(entry['z'])
 mat,alpha=surface(name,img,mode if l>=746 else '')
 ob.data.materials.append(mat)
 if entry.get('mesh')=='valley':mesh_valley(ob,entry)
 if entry.get('mesh')=='silk':mesh_cloth(ob)
 if entry.get('mesh')=='mural':mesh_mural(ob,entry,*img.size)
 static=[all(abs(k[i]-keys[0][i])<1.e-7 for k in keys) if i<len(keys[0]) else True for i in range(6)]
 for row in keys:
  n,x,y,s,value,*ang=row
  ob.location.xy=((x-960.)/100,(284.-y)/100)
  ob.scale=(s,s,1)
  ob.rotation_euler.z=math.radians(ang[0] if ang else 0)
  if not (static[1] and static[2]):ob.keyframe_insert(data_path='location',frame=n,group='Camera')
  if not static[3]:ob.keyframe_insert(data_path='scale',frame=n,group='Scale')
  if not static[5]:ob.keyframe_insert(data_path='rotation_euler',index=2,frame=n,group='Pivot')
  alpha.default_value=value
  if not static[4]:alpha.keyframe_insert(data_path='default_value',frame=n,group='Opacity')
 watch(ob,f,l);linear(ob);linear(mat.node_tree)
 if img.packed_file is not None and hasattr(img,'buffers_free'):img.buffers_free()
def collect():
 items=[]
 for label,fn,mode in C['layers']:
  path=ROOT/fn
  obj=json.loads(path.read_text(encoding='utf-8-sig'))
  ls=sorted(obj['layers'],key=lambda l:l['z'])
  for row in ls:
   if row['keys'][0][0]<=end and row['keys'][-1][0]>=start:items.append((row,label,mode))
 # Depth order within the moving scroll is independent of the scene tree.
 if key in ('S02','S03'):
  ids=[i for i,(q,_,_) in enumerate(items) if q['file'].replace(chr(92),'/').startswith('S02/verse/')]
  if ids:
   order=sorted([items[i] for i in ids],key=lambda q:q[0]['z'])
   for i,x in zip(ids,order):items[i]=x
 if key in ('S05','S11'):
  # Supplemental light sources are lower in Z than the two gate masks.
  items.sort(key=lambda entry:entry[0]['z'])
 if key=='S08':
  # The two opening lines print across both the paper and the departing veil.
  front=[(q,"03 · Front lettering",mode) for q,label,mode in items if q.get("front")]
  items=[r for r in items if not r[0].get("front")]+front
 if key=='S07':
  ids=[i for i,(q,b,m) in enumerate(items) if q['file'].replace(chr(92),'/').startswith('S07/cord/')]
  rows=sorted((items[i] for i in ids),key=lambda k:k[0]['z'])
  for i,row in zip(ids,rows):items[i]=row
 if key=='S06':
  ids=[i for i,(q,b,m) in enumerate(items) if q['file'].replace(chr(92),'/').startswith('S06/mural/')]
  ordered=sorted((items[i] for i in ids),key=lambda k:k[0]['z'])
  for i,row in zip(ids,ordered):items[i]=row
 return items
items=collect()
print('Planes:',len(items),flush=True)
for i,(entry,label,mode) in enumerate(items):
 z=24.*(i+1)/(len(items)+2)-12.
 animate(entry,label,mode,z,i+1)
 if key=='S02' and i+1<len(items) and entry['file'].startswith('S02/verse/') and not items[i+1][0]['file'].startswith('S02/verse/'):dust(z+8/(len(items)+2))
 if i%100==0:print('Layer',i,entry['name'],flush=True)
for n,desc in C['cues'].items():sc.timeline_markers.new(str(n)+'  '+desc,frame=int(n))
sc.frame_set(C['preview'])
sc['Art direction']='Multiplane ink animation. 25 fps. One unit = 100 px. Reference origin at y=256.'
sc['Exposure']='Timecode uses original global frames. Authoring changes are local to this Blender file.'
notes=bpy.data.texts.new('Start here')
notes.write('A Necessary Message / '+sc.name+'\n\nF'+str(start)+' to F'+str(end)+', 25 frames per second. Camera view is active.\nThe numbered collections contain separately editable paintings. Use Material Preview or Rendered view.\nAdjust fading in each material at the Opacity value. Rendered frames in this file use stochastic transparency.\nThe review MP4 uses the same layers via the offline compositor and deterministic alpha blending.\n')
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.type='MATERIAL'
out=folder/(key+'.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('SAVED',str(out),'images',len(images),'unpacked',sum(i.packed_file is None for i in images.values()),flush=True)
if len(ARGS)>1:
 # After saving the complete editable project, release drawings not exposed
 # on the proof frames. This limits Cycles memory on the 16 GB notebook.
 frames=list(map(int,ARGS[1:]))
 discard=[ob for ob in sc.objects if 'In' in ob and not any(ob['In']<=n<=ob['Out'] for n in frames)]
 print('Post-save proof subset. Releasing',len(discard),'unexposed planes.',flush=True)
 if discard:
  bpy.data.batch_remove(ids=discard)
  bpy.data.orphans_purge(do_recursive=True)
 (folder/'review').mkdir(exist_ok=True)
 for n in map(int,ARGS[1:]):
  sc.frame_set(n)
  sc.render.filepath=str(folder/'review'/('blender_%04d.png'%n))
  bpy.ops.render.render(write_still=True)
