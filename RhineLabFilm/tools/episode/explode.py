"""Reassemble the 17 editable archive parts for the technical insert."""
import bpy as b
from pathlib import Path
import math
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
out=root/'release/episode/long'
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='X-001   /   Exploded assembly'
with b.data.libraries.load(str(root/'assets/archive.blend'),link=False) as (src,dst):
    dst.objects=src.objects
parts=list(dst.objects)
assert len(parts)==17
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1440
s.render.resolution_y=810
s.render.resolution_percentage=100
s.render.fps=25
s.frame_start=1;s.frame_end=300
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=9
s.render.filepath='//frames/'
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Paper')
s.world.color=(.88,.85,.795)
q=s.display.shading
q.light='STUDIO';q.studio_light='paint.sl'
q.color_type='OBJECT';q.background_type='WORLD';q.show_specular_highlight=True
q.show_cavity=True;q.cavity_type='WORLD';q.show_object_outline=True;q.object_outline_color=(.23,.19,.15)
s.display.render_aa='8'
def props(name):
    if name.startswith('Carbon'):return -4.5,(.008,.008,.007)
    if name.startswith(('Printed','Index')):return -4.5,(.95,.91,.83)
    if name.startswith('Frosted'):return -3.05,(.55,.50,.41)
    if name.startswith(('Case','Moulded','Champagne')):return -3.05,(.19,.15,.10)
    if name.startswith('Titanium'):return -2.1,(.25,.20,.15)
    if name.startswith('Ivory'):return -1.55,(.93,.9,.8)
    if name.startswith('Optical_Edges'):return -.45,(.41,.38,.36)
    if name.startswith('Internal'):return .52,(.82,.78,.69)
    if name.startswith('Amber'):return 1.6,(1.,.235,.016)
    if name.startswith('Optical_Diffuser'):return 4.5,(.79,.77,.72)
    if name.startswith('Subsurface'):return 3.42,(.36,.32,.26)
    return 2.5,(.085,.07,.056)
for o in parts:
    s.collection.objects.link(o)
    h,co=props(o.name);o.color=(*co,1)
    pos=o.location.copy();o.hide_render=False
    for f,u in [(1,0),(28,0),(125,1),(188,1),(275,0),(300,0)]:
        o.location=pos+Vector((0,h*u,0));o.keyframe_insert('location',frame=f)
cam=b.data.objects.new('Assembly view',b.data.cameras.new('Plate'))
s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO'
for f,x,y,z,w in [(1,3,-19,3,8.8),(28,8,-18,5,9),(125,17,-10,5,13.3),(188,18,-7,4,13.3),(275,9,-18,6,9),(300,4,-19,3,8.8)]:
    p=Vector((0,0,1.85))
    cam.location=p+Vector((x,y,z))
    cam.rotation_euler=(p-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=w
    for k in ('location','rotation_euler'):cam.keyframe_insert(k,frame=f)
    cam.data.keyframe_insert('ortho_scale',frame=f)
for screen in b.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.shading.color_type='OBJECT'
            a.spaces.active.overlay.show_overlays=False
s.frame_set(147)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Archive-Exploded.blend'),compress=True)
