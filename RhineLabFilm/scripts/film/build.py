"""Build one editable scene in Blender. No video decoder or reference media."""
import bpy as b, os, sys, json, math, random
from math import sin,cos,tan,pi,exp,radians,sqrt,atan2,acos,hypot,floor
from mathutils import Vector,Matrix,Quaternion,Euler
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import ROOT as root, CUTS, MOD, CUES, sample_count
os.chdir(root)
def run(name):
 path=root/'scripts'/name
 exec(compile(path.read_text('utf8'),str(path),'exec'),globals())
def read(name):
 return json.loads((root/'assets'/name).read_text('utf8'))
run('film/primitives.py')
def build(which):
 global s,r,scene_name,lo,hi,C,cam,hud,black,paper,white,randomizer,V
 scene_name=which;lo,hi,label=CUTS[which]
 b.ops.wm.read_factory_settings(use_empty=True)
 b.context.preferences.filepaths.save_version=0
 s=b.context.scene;s.name=label
 s.frame_start=lo;s.frame_end=hi;s.frame_set(lo)
 r=s.render;r.fps=25;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
 r.engine='CYCLES';r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=6
 r.filepath='//cache/film/'+which+'/'
 s.cycles.samples=sample_count(which,lo);s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False
 s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=40;s.cycles.min_transparent_bounces=32
 s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.35
 s.view_settings.view_transform='Standard';s.view_settings.look='None'
 s.world=b.data.worlds.new('Ground • '+which);s.world.use_nodes=True
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=col('000000')
 C=collection('00    Camera  /  '+which)
 cam=obj('Camera • '+which,b.data.cameras.new('Lens • '+which),loc=(960,-540,4500));s.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=1920;cam.data.clip_start=.1;cam.data.clip_end=30000
 hud=obj('Typesetter origin',None,None,(960,-540,0))
 randomizer=random.Random(7861)
 black=flat('Carbon','030403');paper=flat('Milk','e9eceb');white=flat('Light','ffffff')
 V=read('vectors.json')
 run('typography.py')
 run('film/studio.py')
 run('film/'+MOD.get(which,which)+'.py')
 for a in b.data.actions:
  for fc in a.fcurves:
   for pt in fc.keyframe_points:
    pt.interpolation='CONSTANT' if 'hide_' in fc.data_path or 'Typing' in fc.data_path else 'LINEAR'
 for screen in b.data.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
    sp.shading.color_type='MATERIAL';sp.shading.light='FLAT';sp.clip_end=50000;sp.clip_start=.1
 s.frame_set(int(s.get('view_frame',(lo+hi)//2)))
 print('BUILT',which,lo,hi,len(s.objects),'objects',sum(1 for o in s.objects if o.type=='FONT'),'texts',flush=True)
 folder=root/'cache/segments';folder.mkdir(exist_ok=True,parents=True)
 b.ops.wm.save_as_mainfile(filepath=str(folder/(which+'.blend')),compress=True)
for n in sys.argv[sys.argv.index('--')+1:]:build(n)
