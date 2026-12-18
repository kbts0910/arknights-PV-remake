"""Build the editable shot. Run from Blender in background mode."""
import bpy as b, os, sys, json, math
from math import sin,cos,pi,exp,radians,sqrt
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def run(name):
 path=root/'scripts'/name
 exec(compile(path.read_text('utf8'),str(path),'exec'),globals())
def read(name):
 return json.loads((root/'assets'/name).read_text('utf8'))
D={int(k):v for k,v in read('motion.json').items()}
V=read('vectors.json')
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='VISIT   /   X-001'
s.frame_start=169;s.frame_end=1024
r=s.render;r.fps=25;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
r.engine='CYCLES';r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=5;r.filepath='//cache/shot/'
s.cycles.samples=36;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=18
s.cycles.pixel_filter_type='BOX'
s.view_settings.view_transform='Standard';s.view_settings.look='None'
b.context.preferences.filepaths.save_version=0
run('film/primitives.py')
C=collection('00    Camera & timecode')
cam=obj('Visit • 36mm gate',b.data.cameras.new('Archive camera'));s.camera=cam;cam.data.lens=72;cam.data.clip_start=.05;cam.data.clip_end=800
hud=obj('Screen • 1920 x 1080',None,cam,(0,0,-4))
def focal(f,lens):
 key(cam.data,'lens',f,lens);u=4*36/lens/1920;key(hud,'scale',f,(u,u,.00006))
focal(672,72)
s.world=b.data.worlds.new('Porcelain');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=col('eae5e2')
black=flat('Carbon','030403');paper=flat('Milk','e9eceb')
for f,title in [(169,'Access'),(229,'Rhine'),(278,'Identity'),(364,'Request'),(422,'Reading'),(487,'Orbit'),(546,'Core'),(569,'Welcome'),(673,'Archive'),(730,'Return'),(765,'X-001'),(814,'Lift'),(856,'Scan'),(943,'Retract'),(971,'Clarity'),(990,'Loaded')]:
 s.timeline_markers.new(title,frame=f)
run('titles.py')
if '--titles' not in sys.argv:
 run('archive.py')
 if '--segment' in sys.argv:run('film/dock.py')
run('compositor.py')
seq=s.sequence_editor_create();sound=seq.strips.new_sound('Source • 6.76—41.00',str(root/'assets/visit.wav'),1,169)
s.render.use_sequencer=False
for a in b.data.actions:
 for fc in a.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='CONSTANT' if 'hide_' in fc.data_path or 'Typing' in fc.data_path else 'LINEAR'
s.frame_set(355 if '--titles' in sys.argv else 900)
for screen in b.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='MATERIAL';sp.shading.light='FLAT'
b.ops.file.pack_all()
target='cache/Titles.blend' if '--titles' in sys.argv else 'cache/segments/visit.blend' if '--segment' in sys.argv else 'Visit.blend'
(root/target).parent.mkdir(exist_ok=True,parents=True)
b.ops.wm.save_as_mainfile(filepath=str(root/target),compress=True)
