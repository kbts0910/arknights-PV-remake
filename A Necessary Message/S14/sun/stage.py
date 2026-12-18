"""Blender: perspective stage with opaque reliefs, curved shells, an animated
ribbon and a registered pinhole lens. This file deliberately keeps the stage
free of the print, letterboxing and foreground optical overlays."""
import bpy, numpy as np, json, math, sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
ROOT=D.parent.parent
MODEL=D/'model'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
r=sc.render
sc.name='XIV · From the ground'
sc.frame_start=4895;sc.frame_end=5113
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
r.engine='CYCLES';sc.cycles.samples=12
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=64
sc.cycles.pixel_filter_type='BOX'
r.resolution_x=1920;r.resolution_y=816;r.resolution_percentage=100
r.fps=25;r.fps_base=1.;r.dither_intensity=0.;r.threads_mode='FIXED';r.threads=6
r.film_transparent=False;r.filepath='//renders/Study_'
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
sc.view_settings.view_transform='Raw';sc.view_settings.look='None'
sc.world=bpy.data.worlds.new('Unexposed negative')
sc.world.color=(.006,.006,.009)
bpy.context.preferences.filepaths.save_version=0
bins={}
def bin(name):
 if name not in bins:
  col=bpy.data.collections.new(name);sc.collection.children.link(col)
  bins[name]=col
 return bins[name]
def link(obj,name):
 bin(name).objects.link(obj)
 return obj
def linear(obj):
 data=obj.animation_data
 if data is None or not data.action:return
 for layer in data.action.layers:
  for strip in layer.strips:
   a=strip.channelbag(data.action_slot)
   if a is not None:
    for fc in a.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
def geom(label,group,vertices,faces,uv=None):
 me=bpy.data.meshes.new(label)
 me.from_pydata(vertices.reshape(-1,3).tolist(),[],faces.tolist() if isinstance(faces,np.ndarray) else faces)
 me.update()
 ob=link(bpy.data.objects.new(label,me),group)
 if uv is not None:
  layer=me.uv_layers.new(name='Registration')
  vi=np.empty(len(me.loops),dtype='int32')
  me.loops.foreach_get('vertex_index',vi)
  layer.data.foreach_set('uv',np.ascontiguousarray(uv.reshape(-1,2)[vi],dtype='float32').ravel())
 return ob
def colour(ob,path=None,alpha=True,rgb=(.12,.09,.13),keys=None):
 m=bpy.data.materials.new(ob.name+' · Gouache')
 m.use_nodes=True;m.diffuse_color=(*rgb,1.)
 t=m.node_tree;t.nodes.clear()
 def node(type,x,y):
  z=t.nodes.new(type);z.location=(x,y)
  return z
 def join(o,p):t.links.new(o,p)
 end=node('ShaderNodeOutputMaterial',690,0)
 base=node('ShaderNodeEmission',170,150);base.inputs[0].default_value=(*rgb,1.)
 if path is not None:
  tex=node('ShaderNodeTexImage',-580,200)
  img=bpy.data.images.load(str(path),check_existing=True)
  img.alpha_mode='STRAIGHT';img.colorspace_settings.name='Non-Color'
  img.pack();tex.image=img;tex.interpolation='Linear';tex.extension='EXTEND'
  join(tex.outputs['Color'],base.inputs[0])
 if alpha:
  a=node('ShaderNodeMath',-135,0);a.operation='MULTIPLY'
  a.inputs[0].default_value=1.
  if path is not None:join(tex.outputs['Alpha'],a.inputs[0])
  at=a.inputs[1];at.default_value=1.
  if keys is not None:
   for key,val in keys:
    at.default_value=float(val)
    at.keyframe_insert(data_path='default_value',frame=int(key))
   linear(t)
  clear=node('ShaderNodeBsdfTransparent',170,-140)
  mix=node('ShaderNodeMixShader',455,0)
  join(a.outputs[0],mix.inputs[0]);join(clear.outputs[0],mix.inputs[1]);join(base.outputs[0],mix.inputs[2])
  join(mix.outputs[0],end.inputs[0])
 else:join(base.outputs[0],end.inputs[0])
 ob.data.materials.append(m)
def camera():
 data=bpy.data.cameras.new('Registered tilt / 36 mm gate')
 ob=link(bpy.data.objects.new('Dolly · 219 keys',data),'00 / Cameras')
 data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.lens=36.*2211.37884/1920
 data.clip_start=.04;data.clip_end=1600.;data.passepartout_alpha=1.
 for row in np.loadtxt(D/'rig.csv',delimiter=','):
  n=int(row[0])
  ob.location=row[4:7];ob.rotation_euler=row[7:10]
  ob.keyframe_insert(data_path='location',frame=n);ob.keyframe_insert(data_path='rotation_euler',frame=n)
 linear(ob)
 sc.camera=ob
 data=bpy.data.cameras.new('Costume detail')
 data.lens=68.5;data.clip_end=1600.
 alt=link(bpy.data.objects.new('Inspection · shoulder',data),'00 / Cameras')
 alt.location=(.86,9.68,1.11)
 alt.rotation_euler=(Vector((0.,18.34,.89))-alt.location).to_track_quat('-Z','Y').to_euler()
 return ob
def quads(rows,cols):
 return [(a,a+cols,a+cols+1,a+1) for a in range(cols*(rows-1)) if (a+1)%cols]
def terrain():
 # Where two distant peaks share a depth interval, keep their ordering by
 # routing only the covered portions of the far surface behind the near one.
 zrange={'Cloud':(310,372),'North':(265,295),'Distant':(255,263),'West':(165,254),
  'East':(114,161),'Low':(103,112),'Fireball':(300,302),'Corona':(93,96),'Moraine':(33,88)}
 for name in ['hills','snow']:
  for layer in json.loads((D/(name+'.json')).read_text(encoding='utf8'))['layers']:
   label=layer['name'];f=np.load(ROOT/layer['surface'])
   pts=f['vertices'].copy()
   if label in zrange:
    lo,hi=zrange[label]
    rat=np.clip(pts[:,:,1],lo,hi)/pts[:,:,1]
    pts[:,:,0]*=rat;pts[:,:,1]*=rat
    pts[:,:,2]=1.77878049+(pts[:,:,2]-1.77878049)*rat
   elif label=='SnowSoft':pts[:,:,2]+=.0008
   ob=geom(label,'01 / Terrain' if name=='hills' else '02 / Ice',pts,quads(*pts.shape[:2]),f['uv'])
   colour(ob,ROOT/layer['file'],True,keys=([(k[0],k[4]) for k in layer['keys']] if label=='SnowSoft' else None))
   ob['Surface data']=layer['surface']
def add_shapes(ob,name,poses,series):
 ob.shape_key_add(name='Basis',from_mix=False)
 for j,n in enumerate(poses):
  shape=ob.shape_key_add(name=name+' '+str(n),from_mix=False)
  shape.data.foreach_set('co',np.asarray(series[j],dtype='float32').ravel())
  for k in (j-1,j,j+1):
   if k<0 or k>=len(poses):continue
   shape.value=float(k==j)
   shape.keyframe_insert(data_path='value',frame=int(poses[k]))
 linear(ob.data.shape_keys)
def costume():
 master=link(bpy.data.objects.new('Wardrobe · planted at 18.34 m',None),'03 / Traveller')
 master.empty_display_size=.15;master.empty_display_type='CUBE'
 master.location=(.0166,18.338,0.)
 bpy.context.view_layer.update()
 parts=json.loads((D/'silhouette.json').read_text(encoding='utf8'))
 silk=np.load(MODEL/'Silk.npz')
 for label in parts:
  data=np.load(MODEL/(label+'.npz'))
  ob=geom(label,'03 / Traveller',data['v'],data['tri'],data['uv'])
  ob.parent=master;ob.matrix_parent_inverse=master.matrix_world.inverted()
  ob['Geometry']='Closed relief. Back and thickness inferred.'
  colour(ob,MODEL/(label+'.png'),False)
  if label=='Tail':
   ob.shape_key_add(name='Basis',from_mix=False)
   sk=ob.shape_key_add(name='Wind',from_mix=False)
   sk.data.foreach_set('co',data['wind'].ravel())
   for n,amt in silk['wind']:
    sk.value=float(amt);sk.keyframe_insert(data_path='value',frame=int(n))
   linear(ob.data.shape_keys)
 ob=geom('Pennant','04 / Silk',silk['motion'][0],silk['quad'])
 ob.parent=master;ob.matrix_parent_inverse=master.matrix_world.inverted()
 colour(ob,None,False,rgb=(.135,.087,.103))
 add_shapes(ob,'Wind',silk['frames'],silk['motion'])
 for layer in json.loads((D/'body.json').read_text())['layers']:
  if layer.get('unit')!='shade':continue
  p=ROOT/layer['file'];img=bpy.data.images.load(str(p),check_existing=True)
  w,h=img.size;x,y=layer['pin']
  u,v=np.meshgrid(np.linspace(0.,1.,31),np.linspace(0.,1.,13))
  sx=x+865.+w*u-.5;sy=y+388.+v*h-.5
  yy=2211.37884*1.77878049/(sy-408.)
  xx=(sx-960.)*yy/2211.37884
  z=.0016 if layer['name']=='SnowOcclusion' else .002
  pos=np.dstack((xx,yy,np.full_like(yy,z)))
  ob=geom(layer['name'],'02 / Ice',pos,quads(*u.shape),np.dstack((u,1.-v)))
  colour(ob,p)
cam=camera()
terrain();costume()
sc['Scale']='Approximate, assuming crown-to-heel height of 1.70 m.'
sc['Take']='F4895-5113. Physical stage before atmospheric exposure and aperture. The final is in S14a.'
for n,s in [(4895,'Ice'),(4911,'Horizon'),(4968,'Neutral view'),(5010,'Turn of wind'),(5113,'Final approach')]:
 sc.timeline_markers.new(s,frame=n)
sc.frame_set(4968)
for scr in bpy.data.screens:
 for ar in scr.areas:
  if ar.type=='VIEW_3D':
   p=ar.spaces.active
   p.region_3d.view_perspective='CAMERA';p.overlay.show_overlays=False
   p.shading.type='MATERIAL';p.clip_end=1600.
   p.region_3d.view_location=(0.,18.338,.87)
text=bpy.data.texts.new('Start here')
text.write('The camera tracks the oncoming glacier at 25 fps. Use the inspection camera to see how the reliefs stand off from each other. The traveller is a stylized low relief, without anatomical rigging. The matching compositing file is S14a.blend. Atmospheric filters, fades and border work are separate there.')
def clay():
 # Alternate scene for checking edge thickness, seams and the pennant.
 # Share meshes and their shape animation with the colour scene.
 test=bpy.data.scenes.new('XIV · Relief inspection')
 test.frame_start=4895;test.frame_end=5113
 for key in ('03 / Traveller','04 / Silk'):test.collection.children.link(bins[key])
 def part(obj):test.collection.objects.link(obj);return obj
 camera=bpy.data.cameras.new('Inspector / 65 mm')
 camera.lens=65;camera.sensor_width=36;camera.sensor_fit='HORIZONTAL'
 target=Vector((.15,18.34,.85))
 dolly=part(bpy.data.objects.new('Relief · orbit',camera))
 for n,angle in [(4895,-27),(4968,0),(5045,29),(5113,49)]:
  a=math.radians(angle)
  dolly.location=(target.x+math.sin(a)*5.19,target.y-math.cos(a)*5.19,1.22)
  dolly.rotation_euler=(target-dolly.location).to_track_quat('-Z','Y').to_euler()
  for d in ['location','rotation_euler']:dolly.keyframe_insert(data_path=d,frame=n)
 test.camera=dolly
 light=bpy.data.worlds.new('North wall')
 light.color=(.37,.41,.48);test.world=light
 def soft(label,pos,energy,radius,tone):
  lamp=bpy.data.lights.new(label,'AREA');lamp.energy=energy;lamp.shape='DISK';lamp.size=radius;lamp.color=tone
  obj=part(bpy.data.objects.new(label,lamp));obj.location=pos
  obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
 soft('Large octabox',(-2.1,16.3,3.6),174.,2.35,(1.,.89,.76))
 soft('Kicker',(1.55,19.7,2.95),246.,1.5,(.86,.92,1.))
 me=bpy.data.meshes.new('Grey card')
 me.from_pydata([(-22,-10,-.004),(22,-10,-.004),(22,50,-.004),(-22,50,-.004)],[],[(0,1,2,3)])
 ground=part(bpy.data.objects.new('Floor',me))
 mat=bpy.data.materials.new('Fired clay · neutral');mat.use_nodes=True
 node=mat.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=(.37,.365,.361,1.)
 node.inputs['Roughness'].default_value=.67
 ground.data.materials.append(mat)
 test.view_layers[0].material_override=mat
 rr=test.render;rr.engine='CYCLES';rr.resolution_x=1280;rr.resolution_y=896
 rr.resolution_percentage=100;rr.fps=25;rr.threads_mode='FIXED';rr.threads=6
 test.cycles.samples=10;test.cycles.use_denoising=True;test.cycles.max_bounces=2
 test.frame_set(5045)
 rr.filepath='//renders/Clay_'
 return test
clay_scene=clay()
text.write('\nRelief inspection is a second scene with neutral clay material and orbiting camera. It shares the original geometry. Frame 5045 gives an oblique view of the hem.')
output=D.parent/'Valley.blend'
r.filepath='//renders/Study_'
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
print('Stage',output,'textures',len(bpy.data.images),'missing',sum(1 for a in bpy.data.images if a.source=='FILE' and not a.packed_file),flush=True)
if '--' in sys.argv:
 folder=D.parent/'review';folder.mkdir(exist_ok=True)
 for p in sys.argv[sys.argv.index('--')+1:]:
  if p.startswith('clay'):
   clay_scene.frame_set(int(p[4:]))
   clay_scene.render.filepath=str(folder/('relief_'+p+'.png'))
   bpy.ops.render.render(write_still=True,scene=clay_scene.name)
   continue
  sc.frame_set(4968 if p=='detail' else int(p))
  sc.camera=bpy.data.objects['Inspection · shoulder'] if p=='detail' else cam
  r.filepath=str(folder/('relief_'+p+'.png'))
  bpy.ops.render.render(write_still=True)
