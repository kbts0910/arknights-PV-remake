"""Assemble the deforming last, real camera and reflecting ground in Blender 5.3."""
import bpy,math,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
U=D.parent
src=np.load(D/'animation.npz',allow_pickle=False)
ts=list(map(int,src['frames']))
cam=src['cam'];plane=float(src['plane'])
F,CX,CY,pitch=map(float,src['lens'])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='VI · Walk on the ice'
sc.frame_start=ts[0];sc.frame_end=ts[-1]
r=sc.render;r.engine='CYCLES'
r.resolution_percentage=100;r.resolution_x=1920;r.resolution_y=816;r.fps=25
r.threads_mode='FIXED';r.threads=6
r.dither_intensity=.4;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.filepath='//renders/Geometry_'
sc.cycles.samples=16;sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.038
sc.cycles.max_bounces=3;sc.cycles.glossy_bounces=2;sc.cycles.diffuse_bounces=1
sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS'
sc.view_settings.view_transform='Raw';sc.view_settings.look='None'
sc.world=bpy.data.worlds.new('Pale winter sky')
sc.world.color=(.79,.83,.86)
if not sc.world.use_nodes:sc.world.use_nodes=True
w=sc.world.node_tree
w.nodes.clear()
background=w.nodes.new('ShaderNodeBackground')
background.inputs[0].default_value=(.65,.70,.76,1.)
backout=w.nodes.new('ShaderNodeOutputWorld')
w.links.new(background.outputs[0],backout.inputs[0])
def collection(label):
 c=bpy.data.collections.new(label);sc.collection.children.link(c);return c
cast=collection('01 · Last and calf')
ice=collection('02 · Ice')
lens=collection('03 · Camera and marks')
def bind(tree,a,b):
 if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,b)
 else:b.default_value=a
def node(t,typ,x,y,name=''):
 a=t.nodes.new(typ);a.location=(x,y)
 if name:a.name=a.label=name
 return a
def op(t,fn,a,b,x,y):
 v=node(t,'ShaderNodeMath',x,y);v.operation=fn
 bind(t,a,v.inputs[0]);bind(t,b,v.inputs[1])
 return v.outputs[0]
def tint(t,a,b,k,x,y,op='MIX',title=''):
 v=node(t,'ShaderNodeMixRGB',x,y,title);v.blend_type=op
 for i,s in enumerate((k,a,b)):bind(t,s,v.inputs[i])
 return v.outputs[0]
def paint(label):
 mat=bpy.data.materials.new(label)
 if not mat.use_nodes:mat.use_nodes=True
 t=mat.node_tree;t.nodes.clear()
 out=node(t,'ShaderNodeOutputMaterial',1050,125)
 return mat,t,out
def enamel():
 mat,t,out=paint('Gouache · blue leather and parchment')
 mat.diffuse_color=(.03,.06,.12,1)
 attr=node(t,'ShaderNodeVertexColor',-780,380,'Painted panels')
 attr.layer_name='Gouache'
 light=node(t,'ShaderNodeLayerWeight',-820,20,'Edge')
 light.inputs[0].default_value=.45
 edge=op(t,'POWER',light.outputs['Facing'],5.5,-588,0)
 edge=op(t,'MULTIPLY',edge,.38,-390,0)
 col=tint(t,attr.outputs[0],(.38,.49,.55,1.),edge,-110,290,'ADD','Cold rim')
 ao=node(t,'ShaderNodeAmbientOcclusion',-90,-155,'Between panels')
 ao.inputs['Distance'].default_value=.031;ao.samples=2
 col=tint(t,col,ao.outputs['Color'],.19,159,259,'MULTIPLY','Local shadow')
 em=node(t,'ShaderNodeEmission',662,233)
 bind(t,col,em.inputs['Color']);bind(t,em.outputs[0],out.inputs[0])
 return mat
def keys(ob,how='LINEAR'):
 data=ob.animation_data
 if not data or not data.action:return
 for la in data.action.layers:
  for st in la.strips:
   a=st.channelbag(data.action_slot)
   if a:
    for curve in a.fcurves:
     for p in curve.keyframe_points:p.interpolation=how
def shell(tag,mat):
 pts=src[tag+'_points']
 original=src[tag+'_last']
 triangles=src[tag+'_faces']
 base=src[tag+'_colour']
 label='Left boot' if tag=='L' else 'Right boot · cross-laced'
 me=bpy.data.meshes.new(label)
 me.from_pydata(original.tolist(),[],triangles.tolist());me.update()
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),np.bool_))
 a=me.color_attributes.new(name='Gouache',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',np.c_[base,np.ones(len(base))].astype(np.float32).ravel())
 ob=bpy.data.objects.new(label,me)
 cast.objects.link(ob)
 me.materials.append(mat)
 for item in src[tag+'_parts']:
  name,l,h=str(item).split('|')
  g=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
  g.add(list(range(int(l),int(h))),1.,'REPLACE')
 g=ob.vertex_groups.new(name='Ankle hinge')
 w=src[tag+'_ankle']
 for v in np.unique(w):
  if v>.0001:g.add(np.where(w==v)[0].tolist(),float(v),'REPLACE')
 ob.shape_key_add(name='Basis',from_mix=False)
 for i,n in enumerate(ts):
  shape=ob.shape_key_add(name=f'{n} · {src[tag+"_stance"][i]}',from_mix=False)
  shape.data.foreach_set('co',np.ascontiguousarray(pts[i]).ravel())
  end=ts[i+1]-1 if i<len(ts)-1 else n
  for f,amount in sorted(set([(n-1,0.),(n,1.),(end,1.),(end+1,0.)])):
   shape.value=amount;shape.keyframe_insert(data_path='value',frame=f)
 keys(me.shape_keys)
 ob['Coordinates']='metres · forward +Y · up +Z'
 ob['Model']='Lofted last, flexing outsole, heel, leather upper, cuff, trim and shin'
 print(label,len(me.vertices),'points',len(me.polygons),'faces',len(me.shape_keys.key_blocks),'keys',flush=True)
 return ob
def lens_setup():
 data=bpy.data.cameras.new('Tracking camera · 36 mm sensor')
 data.type='PERSP';data.sensor_fit='HORIZONTAL';data.sensor_width=36.
 data.lens=F*36./1920.
 data.shift_y=(CY-408.)/1920.;data.shift_x=(960.-CX)/1920.
 data.clip_start=.01;data.clip_end=100.
 data.passepartout_alpha=1.
 data.dof.use_dof=True;data.dof.aperture_fstop=7.4;data.dof.aperture_blades=8
 ob=bpy.data.objects.new('Camera · 1920 × 816',data)
 lens.objects.link(ob)
 sc.camera=ob;ob.rotation_euler=(math.pi/2-pitch,0,0)
 # The support receives the focus during each step.
 for i,n in enumerate(ts):
  side=0 if 2412<=n<2438 or n>=2461 else 1
  point=src[('L' if side==0 else 'R')+'_points'][i,0]
  dist=float(np.linalg.norm(point-cam[i]))
  for f in sorted(set((n,ts[i+1]-1 if i+1<len(ts) else n))):
   ob.location=cam[i];ob.keyframe_insert(data_path='location',frame=f,group='Track')
   data.dof.focus_distance=dist
   data.dof.keyframe_insert(data_path='focus_distance',frame=f)
 keys(ob);keys(data)
 for n,v in zip((2398,2414,2437,2463),src['marks']):
  pt=bpy.data.objects.new('Contact · '+str(n),None)
  pt.empty_display_type='CIRCLE';pt.empty_display_size=.027;pt.location=v
  lens.objects.link(pt)
 return ob
def floor_shader():
 mat,t,out=paint('Thin ice · cloudy sky and fractured mirror')
 mat.diffuse_color=(.57,.68,.76,1)
 tc=node(t,'ShaderNodeTexCoord',-1440,265)
 sep=node(t,'ShaderNodeSeparateXYZ',-1240,252)
 bind(t,tc.outputs['Window'],sep.inputs[0])
 grad=node(t,'ShaderNodeValToRGB',-1013,463,'Cloud reflected in the ice')
 ramp=grad.color_ramp
 ramp.elements[0].color=(.36,.433,.506,1)
 ramp.elements[1].color=(.879,.849,.834,1)
 ramp.elements.new(.39).color=(.613,.649,.671,1)
 ramp.elements.new(.77).color=(.849,.819,.806,1)
 bind(t,sep.outputs[1],grad.inputs['Fac'])
 geom=node(t,'ShaderNodeNewGeometry',-1460,-188)
 noise=node(t,'ShaderNodeTexNoise',-1231,-70,'World-locked snow')
 bind(t,geom.outputs['Position'],noise.inputs['Vector'])
 noise.inputs['Scale'].default_value=9.
 noise.inputs['Detail'].default_value=3.6;noise.inputs['Roughness'].default_value=.64
 bump=node(t,'ShaderNodeBump',-811,-109,'Rough frost')
 bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.0055
 bind(t,noise.outputs['Fac'],bump.inputs['Height'])
 rough=node(t,'ShaderNodeBsdfAnisotropic',134,-245,'Reflection')
 rough.inputs['Roughness'].default_value=.18
 rough.inputs['Color'].default_value=(.84,.91,.95,1.)
 bind(t,bump.outputs[0],rough.inputs['Normal'])
 ao=node(t,'ShaderNodeAmbientOcclusion',-733,94,'Wet indentation')
 ao.inputs['Distance'].default_value=.102;ao.samples=3
 c=tint(t,grad.outputs[0],noise.outputs['Fac'],.105,-411,426,'OVERLAY')
 c=tint(t,c,ao.outputs[0],.49,-154,426,'MULTIPLY')
 em=node(t,'ShaderNodeEmission',229,413)
 bind(t,c,em.inputs[0])
 g=op(t,'MULTIPLY',noise.outputs[0],.22,-239,-143)
 g=op(t,'ADD',g,.127,27,66)
 mix=node(t,'ShaderNodeMixShader',728,221)
 for a,b in zip((g,em.outputs[0],rough.outputs[0]),mix.inputs):bind(t,a,b)
 bind(t,mix.outputs[0],out.inputs[0])
 return mat
def surface():
 me=bpy.data.meshes.new('Ice plane')
 me.from_pydata([(-7.,-4.,plane),(7.,-4.,plane),(7.,12.,plane),(-7.,12.,plane)],[],[(0,1,2,3)])
 ob=bpy.data.objects.new('Ice · level at −664 mm',me)
 ice.objects.link(ob);me.materials.append(floor_shader())
 return ob
def info():
 for n,label in ((2394,'Drawing enters'),(2398,'R planted'),(2414,'L planted'),(2418,'R push'),(2424,'R pass'),
                 (2437,'R planted'),(2443,'L push'),(2449,'L pass'),(2463,'L planted'),(2468,'R push'),(2473,'R pass')):
  sc.timeline_markers.new(str(n)+'   '+label,frame=n)
 sc['Shot']='95.76 – 99.28 s · actual geometry study. Compositing in S06.blend'
 sc['Gauge']='1 m = 1000 mm. Positive Y points forward. Z is up.'
 txt=bpy.data.texts.new('使用说明 · Walk')
 txt.write("""雪地脚步的三维动作工程
范围 F2394–2481，25 fps，内画幅 1920 × 816。一个单位等于一米。
两只鞋都有独立网格。按部件分组，鞋底在前掌处弯折，脚踝有柔性过渡。
形态键按原片帧号命名，每帧可以进编辑模式调整各组顶点。连续的重复曝光共用同一形态。
相机沿世界 Y 轴跟拍。冰面反射由 Cycles 计算。四个空物体标记落脚点。
此文件可单独查看三维步态、雕改鞋型及渲染。最终水墨转场、飞雪、布条和景深绘制见 S06.blend。
主片采用同一组姿势数据在离线合成器绘制，镜头色调和靴底积雪根据原画另行处理。
""")
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    a=area.spaces.active
    a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False
    a.shading.type='SOLID';a.shading.color_type='VERTEX';a.shading.light='FLAT'
    a.clip_start=.001;a.clip_end=100.
material=enamel()
a=shell('L',material);b=shell('R',material)
film=lens_setup();iceplane=surface()
info()
sc.frame_set(2422)
bpy.context.view_layer.objects.active=b;b.select_set(True)
out=U/'Walk.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('SAVED',out,flush=True)
# Small deterministic Cycles proofs, with no external texture dependencies.
if '--' in sys.argv:
 try:
  opts=bpy.context.preferences.addons['cycles'].preferences
  opts.compute_device_type='OPTIX'
  opts.refresh_devices()
  gpu=[device for device in opts.devices if device.type=='OPTIX']
  if gpu:
   for device in opts.devices:device.use=device.type=='OPTIX'
   sc.cycles.device='GPU'
   print('Test device',gpu[0].name,flush=True)
 except Exception as ex:print('Cycles CPU',ex,flush=True)
 (U/'review').mkdir(exist_ok=True)
 for n in map(int,sys.argv[sys.argv.index('--')+1:]):
  sc.frame_set(n)
  sc.render.filepath=str(U/'review'/f'walk_{n:04d}.png')
  bpy.ops.render.render(write_still=True)
