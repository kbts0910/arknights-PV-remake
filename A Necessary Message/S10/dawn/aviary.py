"""Open the model and its exposure chart in Blender 5."""
import bpy,sys,json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;SHOT=D.parent
score=json.loads((D/'aviary.json').read_text(encoding='utf8'))
mesh=np.load(D/'aviary.npz')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.name='Under the sun · Flight'
sc.frame_start=3726;sc.frame_end=3911
r=sc.render;r.engine='CYCLES';r.fps=25
sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=24
sc.cycles.samples=12;sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False;sc.cycles.pixel_filter_type='BOX'
r.threads_mode='FIXED';r.threads=6;r.fps_base=1.
r.resolution_percentage=100;r.resolution_x=1920;r.resolution_y=816
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.filepath='//renders/flock_';r.dither_intensity=0.
sc.view_settings.view_transform='Raw';sc.view_settings.look='None'
sc.world=bpy.data.worlds.new('Amber light');sc.world.color=(0,0,0)
def bin_(label,parent=None):
 q=bpy.data.collections.new(label)
 (parent or sc.collection).children.link(q)
 return q

def interpolate(obj,mode='LINEAR'):
 a=obj.animation_data
 if not a or not a.action:return
 for layer in a.action.layers:
  for s in layer.strips:
   block=s.channelbag(a.action_slot)
   if block:
    for f in block.fcurves:
     for key in f.keyframe_points:key.interpolation=mode

def node(tree,kind,x,y):
 n=tree.nodes.new(kind);n.location=x,y;return n
def paint(name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 output=node(t,'ShaderNodeOutputMaterial',987,114)
 light=node(t,'ShaderNodeEmission',539,123)
 return m,t,output,light

rig=bin_('00 · Orthographic camera')
front=bin_('01 · Near birds')
far=bin_('02 · In the distance')
sky=bin_('03 · Lighting study')
def create(label,points,faces,group):
 me=bpy.data.meshes.new(label)
 me.from_pydata(points,[],faces);me.update()
 ob=bpy.data.objects.new(label,me);group.objects.link(ob)
 return ob
def build_camera():
 d=bpy.data.cameras.new('Gate');d.type='ORTHO';d.ortho_scale=19.2
 d.clip_start=.01;d.clip_end=100.
 ob=bpy.data.objects.new('Locked to aperture',d)
 rig.objects.link(ob);ob.location=(0.,0.,32.)
 sc.camera=ob
def matte():
 w,h=9.6,4.08
 ob=create('Wash', [(-w,-h,0),(w,-h,0),(w,h,0),(-w,h,0)],[(0,1,2,3)],sky)
 ob.location=(0,0,-14.)
 mat,t,out,em=paint('Amber at dawn')
 ob.data.materials.append(mat)
 tc=node(t,'ShaderNodeTexCoord',-840,240)
 xyz=node(t,'ShaderNodeSeparateXYZ',-570,180)
 ramp=node(t,'ShaderNodeValToRGB',-290,240)
 t.links.new(tc.outputs['Generated'],xyz.inputs[0])
 t.links.new(xyz.outputs[1],ramp.inputs[0])
 p=ramp.color_ramp;p.interpolation='EASE'
 p.elements[0].color=(.954,.814,.259,1.)
 p.elements[1].color=(.836,.184,.132,1.)
 p.elements.new(.375).color=(.945,.712,.218,1.)
 p.elements.new(.8).color=(.89,.295,.167,1.)
 t.links.new(ramp.outputs[0],em.inputs[0])
 t.links.new(em.outputs[0],out.inputs[0])
def animate(k,points,info):
 isfar=k.startswith('Wind')
 ob=create(k,points[0].tolist(),score['faces'],far if isfar else front)
 for name,(lo,ct) in score['groups'].items():
  group=ob.vertex_groups.new(name=name);group.add(list(range(lo,lo+ct)),1.,'REPLACE')
 ob['Start']=info['motion'][0][0];ob['End']=3911
 ob['Wing beats']='Open Shape Keys, change Evaluation Time to inspect the silhouette.'
 mat,t,out,em=paint('Burnt sienna / '+k)
 ob.data.materials.append(mat)
 alpha=node(t,'ShaderNodeValue',277,454);alpha.name='Sunlight';alpha.label='Apparent density'
 clear=node(t,'ShaderNodeBsdfTransparent',510,288)
 mix=node(t,'ShaderNodeMixShader',765,260)
 em.inputs[0].default_value=(.741,.126,.087,1.) if not isfar else (.82,.238,.115,1.)
 t.links.new(alpha.outputs[0],mix.inputs[0])
 t.links.new(clear.outputs[0],mix.inputs[1])
 t.links.new(em.outputs[0],mix.inputs[2])
 t.links.new(mix.outputs[0],out.inputs[0])
 for i,n in enumerate(info['poses']):
  q=ob.shape_key_add(name=f'Flight · F{n}',from_mix=False)
  q.data.foreach_set('co',points[i].ravel());q.interpolation='KEY_LINEAR'
  if i==0:ob.data.shape_keys.use_relative=False
 keys=ob.data.shape_keys
 times=np.array([q.frame for q in keys.key_blocks])
 if not (np.diff(times)>0).all():raise ValueError(times)
 for n,x,y,z,s,blend,weight in info['motion']:
  ob.location=x,y,z;ob.scale=s,s,s
  ob.keyframe_insert(data_path='location',frame=n)
  ob.keyframe_insert(data_path='scale',frame=n)
  keys.eval_time=float(np.interp(blend,np.arange(len(times)),times))
  keys.keyframe_insert(data_path='eval_time',frame=n)
  a=alpha.outputs[0];a.default_value=.525*weight if isfar else .775*weight
  a.keyframe_insert(data_path='default_value',frame=n)
 for n,on in [(ob['Start']-1,True),(ob['Start'],False)]:
  ob.hide_render=on;ob.hide_viewport=on
  ob.keyframe_insert(data_path='hide_render',frame=n)
  ob.keyframe_insert(data_path='hide_viewport',frame=n)
 interpolate(keys);interpolate(ob);interpolate(t)
 print(k,len(points[0]),len(info['poses']),flush=True)
build_camera();matte()
for k,info in score['tracks'].items():animate(k,mesh[k],info)
for n,label in [(3726,'First reflection'),(3743,'Lead'),(3784,'Separation'),(3807,'Downstroke'),
 (3821,'Wrist turns'),(3845,'Glide'),(3857,'Rim light'),(3874,'Crossing'),(3892,'Exit')]:
 sc.timeline_markers.new(f'{n}  {label}',frame=n)
sc.frame_set(3845)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False
   sp.region_3d.view_perspective='CAMERA';sp.shading.type='MATERIAL'
guide=bpy.data.texts.new('使用说明 · 群鸦')
guide.write("""群鸦运动工程 · F3726–3911
近景六只，远景二十八只。选择 Lead 查看领头鸟，East 由画面右方飞入。
按小键盘 0 切换摄影机。速度与形态键采用 25fps 的全局时间。分组为身体、近侧翼与远侧翼。
每只鸟的形态键使用绝对时间。两侧翼尖可分别折展，羽片有独立长度。身体相对于投影有真实厚度。
这是正面投影下的三维运动研究。深度与背面是按单一机位推测的，背光底为检查用的简化渐变。
最终上色、云层、眩光、铭文和焦点变化在摄影合成工程 S10.blend。
""")
out=SHOT/'Flock.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('SAVED',out,flush=True)
if '--' in sys.argv:
 (SHOT/'review').mkdir(exist_ok=True)
 for n in map(int,sys.argv[sys.argv.index('--')+1:]):
  sc.frame_set(n);sc.render.filepath=str(SHOT/'review'/f'flock_{n}.png')
  bpy.ops.render.render(write_still=True)
