"""Editable 3D strips. Run after loom_data.py with blender -b --factory-startup -P."""
import bpy,sys,json,math
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;SHOT=D.parent;ROOT=SHOT.parent
score=json.loads((D/'loom/score.json').read_text(encoding='utf8'))
travel={n:y for n,y,t in score['timeline']}
clock={n:t for n,y,t in score['timeline']}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='Knots · projection and twist'
sc.frame_start=2690;sc.frame_end=2869
r=sc.render;r.engine='CYCLES'
sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=16
sc.cycles.samples=12;sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.cycles.pixel_filter_type='BOX'
r.threads_mode='FIXED';r.threads=6
r.fps=25;r.fps_base=1.;r.resolution_percentage=100
r.resolution_x=1920;r.resolution_y=816
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.filepath='//renders/cord_';r.dither_intensity=0.
sc.view_settings.view_transform='Raw';sc.view_settings.look='None'
sc.world=bpy.data.worlds.new('Fold shadow');sc.world.color=(0,0,0)
def bin_(label,parent=None):
 q=bpy.data.collections.new(label)
 (parent or sc.collection).children.link(q)
 return q
rig=bin_('00 · Moving aperture')
strips=bin_('01 · Seven silk strips')
joining=bin_('02 · Eyelets and knot drawings')
buckets={}
def interpolate(obj,mode='LINEAR'):
 a=obj.animation_data
 if not a or not a.action:return
 for layer in a.action.layers:
  for s in layer.strips:
   block=s.channelbag(a.action_slot)
   if block:
    for f in block.fcurves:
     for key in f.keyframe_points:key.interpolation=mode
def fresh(label,verts,faces,uv,where):
 mesh=bpy.data.meshes.new(label)
 mesh.from_pydata(verts,[],faces);mesh.update()
 uv0=mesh.uv_layers.new(name='Warp and weft')
 for loop in mesh.loops:uv0.data[loop.index].uv=uv[loop.vertex_index]
 ob=bpy.data.objects.new(label,mesh)
 where.objects.link(ob)
 return ob
def packed(path):
 img=bpy.data.images.load(str(path),check_existing=True)
 img.alpha_mode='STRAIGHT';img.colorspace_settings.name='Non-Color'
 img.pack();return img
def node(tree,kind,x,y):
 n=tree.nodes.new(kind);n.location=x,y;return n
def paint(name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 output=node(t,'ShaderNodeOutputMaterial',987,114)
 light=node(t,'ShaderNodeEmission',539,123)
 return m,t,output,light
def flat(label,img,where,xyz,cut=True):
 w,h=img.size
 ob=fresh(label,[(0,0,0),(0,-h*.01,0),(w*.01,-h*.01,0),(w*.01,0,0)],
          [(0,1,2,3)],[(0.,1.),(0.,0.),(1.,0.),(1.,1.)],where)
 ob.location=xyz
 m,t,out,em=paint(label);ob.data.materials.append(m)
 q=node(t,'ShaderNodeTexImage',-120,102);q.image=img
 q.extension='EXTEND';q.interpolation='Linear'
 t.links.new(q.outputs['Color'],em.inputs[0])
 if cut:
  trans=node(t,'ShaderNodeBsdfTransparent',523,350)
  mix=node(t,'ShaderNodeMixShader',760,228)
  t.links.new(q.outputs['Alpha'],mix.inputs[0])
  t.links.new(trans.outputs[0],mix.inputs[1])
  t.links.new(em.outputs[0],mix.inputs[2])
  t.links.new(mix.outputs[0],out.inputs[0])
 else:t.links.new(em.outputs[0],out.inputs[0])
 t.nodes.active=q
 if hasattr(img,'buffers_free'):img.buffers_free()
 return ob
def camera():
 lens=bpy.data.cameras.new('Paper 19.20');lens.type='ORTHO'
 lens.ortho_scale=19.2;lens.passepartout_alpha=1.
 lens.clip_end=100.;lens.clip_start=.01
 ob=bpy.data.objects.new('Camera · paper advance',lens)
 rig.objects.link(ob);sc.camera=ob
 for n,v in travel.items():
  ob.location=(9.6,-.01*(408.+v),44.)
  ob.keyframe_insert(data_path='location',frame=n,group='Travel')
 interpolate(ob)
 bg=flat('Ivory',packed(D/'paper.png'),rig,(-9.6,4.08,-51.4),False)
 bg.parent=ob;bg.hide_select=True
def cut(ob,f,l):
 for n,state in [(f-1,True),(f,False),(l+1,True)]:
  ob.hide_render=ob.hide_viewport=state
  ob.keyframe_insert(data_path='hide_render',frame=n)
  ob.keyframe_insert(data_path='hide_viewport',frame=n)
def connectors():
 layers=json.loads((D/'joints/layers.json').read_text(encoding='utf-8'))['layers']
 for o in layers:
  f,x,y,*_=o['keys'][0];l=o['keys'][-1][0]
  if f<2690 or f>2869:continue
  family=o['name'].split('_')[0]
  if family not in buckets:buckets[family]=bin_(family,joining)
  x=x*.01;y=-(y+124.+travel[f])*.01
  z=2.65+.01*(o['z']-290)
  ob=flat(o['name'],packed(ROOT/o['file']),buckets[family],(x,y,z))
  ob['Start']=f;ob['End']=l
  cut(ob,f,l)
def dyes(name,info):
 img=packed(D/'loom'/(name+'.png'))
 m,t,out,em=paint('Ochre and carmine · '+name)
 link=t.links.new
 w,h=info['size'];cols,rows=info['tiles']
 a=(w+8)*cols;b=(h+8)*rows
 coord=node(t,'ShaderNodeTexCoord',-1320,105)
 scale=node(t,'ShaderNodeVectorMath',-1100,124);scale.operation='MULTIPLY'
 scale.inputs[1].default_value=((w-1)/a,(h-1)/b,0.)
 link(coord.outputs['UV'],scale.inputs[0])
 weight=node(t,'ShaderNodeValue',-90,368);weight.label='Fresh wash'
 mix=node(t,'ShaderNodeMixRGB',196,119)
 link(weight.outputs[0],mix.inputs[0])
 for i in (0,1):
  position=node(t,'ShaderNodeVectorMath',-791,197-340*i);position.operation='ADD'
  position.label='Tile UV '+str(i+1)
  link(scale.outputs[0],position.inputs[0])
  q=node(t,'ShaderNodeTexImage',-543,192-348*i);q.image=img;q.extension='EXTEND'
  q.label='Ink A' if i==0 else 'Ink B'
  link(position.outputs[0],q.inputs[0]);link(q.outputs['Color'],mix.inputs[i+1])
  last=None
  for n,pose in enumerate(info['poses'],2690):
   row,col=divmod(pose[i],cols)
   if last!=pose[i]:
    position.inputs[1].default_value=((col*(w+8)+4.5)/a,((rows-row-1)*(h+8)+4.5)/b,0.)
    position.inputs[1].keyframe_insert(data_path='default_value',frame=n)
    last=pose[i]
   if i==0:
    weight.outputs[0].default_value=pose[2]
    weight.outputs[0].keyframe_insert(data_path='default_value',frame=n)
 t.nodes.active=q
 link(mix.outputs[0],em.inputs[0]);link(em.outputs[0],out.inputs[0])
 interpolate(t,'CONSTANT')
 return m
def ribbon(name,info):
 anim=np.load(D/'strips'/(name+'.npz'))
 P=anim['p'].copy();P*=np.array([.01,-.01,.01],np.float32)
 frames=anim['frames'].astype(int).tolist();h=len(P[0])
 # A transverse quad is swept through each pair of stations. Z is free to
 # turn under the projected outline. The front and back both carry wash.
 uv=[(i/(h-1),1.-float(j)) for i in range(h) for j in range(2)]
 faces=[(k,k+1,k+3,k+2) for k in range(0,2*h-2,2)]
 ob=fresh(name,P[0].reshape(-1,3).tolist(),faces,uv,strips)
 ob['Stations']=h;ob['Drawings']=len(P)
 ob['Projection']='One unit projects to 100 pixels. Z is depth towards camera.'
 ob['Ink']='Two unrolled painted sections with timed opacity in the material.'
 ob.data.materials.append(dyes(name,info))
 ob.shape_key_add(name='Basis',from_mix=False)
 for i,n in enumerate(frames):
  q=ob.shape_key_add(name=f'Twist {n}',from_mix=False)
  q.data.foreach_set('co',P[i].ravel())
  l=frames[i-1] if i else n;r=frames[i+1] if i<len(frames)-1 else n
  for k in range(l,r+1):
   if k<n:v=(clock[k]-clock[l])/(clock[n]-clock[l])
   elif k>n:v=(clock[r]-clock[k])/(clock[r]-clock[n])
   else:v=1.
   q.value=v
   q.keyframe_insert(data_path='value',frame=k)
 interpolate(ob.data.shape_keys)
 return ob
camera()
for name,info in score['strips'].items():
 ob=ribbon(name,info);print(name,len(ob.data.vertices),'vertices',flush=True)
connectors()
for n,label in [(2690,'Crown'),(2739,'Cross'),(2764,'Diagonal twist'),(2795,'Return'),(2821,'Loop'),(2855,'Dark ink')]:
 sc.timeline_markers.new(f'{n}   '+label,frame=n)
sc.frame_set(2804)
bpy.context.view_layer.objects.active=bpy.data.objects['Gather']
bpy.data.objects['Gather'].select_set(True)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA'
   sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
guide=bpy.data.texts.new('使用说明 · 红绸')
guide.write("""红绸布面与颜料的三维投影练习
F2690–2869。按小键盘 0 切换相机，摄像机沿着纸面移动。
七段布面按透视轮廓、有效宽度和折转方向推算深度。形态键为全局原片帧号。
染色材质使用按时间交替的两块展开色样。眼孔与交叉处使用五组独立的二维补绘。
轴向朝向固定。底纸固定于相机，100 像素等于一个场景单位。
此文件保留可编辑曲面，便于查看折转和投影。三维深度是根据单视角推测。
最终成片使用连续样条、动态笔锋与着色，叠加了开合镜头的红光。详见 S07.blend。
""")
out=SHOT/'Cord.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('SAVED',out,'packed',sum(i.packed_file is not None for i in bpy.data.images),flush=True)
if '--' in sys.argv:
 checks=list(map(int,sys.argv[sys.argv.index('--')+1:]))
 erase=[ob for ob in sc.objects if 'Start' in ob and not any(ob['Start']<=n<=ob['End'] for n in checks)]
 if erase:
  bpy.data.batch_remove(ids=erase);bpy.data.orphans_purge(do_recursive=True)
 (SHOT/'review').mkdir(exist_ok=True)
 for n in checks:
  sc.frame_set(n)
  sc.render.filepath=str(SHOT/'review'/f'cord_{n}.png')
  bpy.ops.render.render(write_still=True)
