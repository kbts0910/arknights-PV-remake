"""Run with blender -b Visit.blend --python-exit-code 1 -P scripts/audit.py"""
import bpy as b
import json
from pathlib import Path
s=b.context.scene
assert s.render.use_motion_blur and s.camera.data.dof.use_dof
assert s.render.motion_blur_position=='CENTER'
assert (s.frame_start,s.frame_end,s.render.fps)==(169,1024,25)
assert (s.render.resolution_x,s.render.resolution_y)==(1920,1080)
assert not any(im.source in ('MOVIE','SEQUENCE') for im in b.data.images)
assert not b.data.movieclips and not b.data.libraries
assert all(im.packed_file for im in b.data.images if im.source=='FILE')
assert all(sound.packed_file for sound in b.data.sounds)
text=[o for o in s.objects if o.type=='FONT']
assert len(text)==39 and all(o.data.font.packed_file and o.data.body for o in text)
assert all(o.data.offset==0 for o in text)
assert s.use_nodes and s.render.use_compositing and s.render.film_transparent
assert {x.layer for x in s.node_tree.nodes if x.type=='R_LAYERS'}=={'Plate','Captions'}
assert s.view_layers['Captions'].samples==96
assert any(x.type=='BLUR' and x.filter_type=='GAUSS' for x in s.node_tree.nodes)
assert not any(im.name.startswith('caption') for im in b.data.images)
assert all(o.name.split('.')[0] in {'Trace','Outside','Inside','Gate A','Gate B','Left','Right','Orbital','Core'} for o in s.objects if o.type=='CURVE')
captions=json.loads((Path(__file__).resolve().parents[1]/'assets/captions.json').read_text('utf8'))
for a,z,txt in captions:
 assert s.objects[txt].type=='FONT' and s.objects[txt].data.body==txt
 assert s.objects[txt].data.font.name.startswith('Noto Sans SC Medium')
 assert not s.objects[txt].modifiers
for o in text:
 if 'Typing' in o.modifiers:
  assert [c.material_index for c in o.data.body_format]==list(range(len(o.data.body)))
print('TYPE',len(text),'editable lines and marks',len(captions),'captions',sorted({o.data.font.name for o in text}))
def visible_letters(name):
 o=s.objects[name].evaluated_get(b.context.evaluated_depsgraph_get())
 me=o.to_mesh()
 try:
  visible={f.material_index for f in me.polygons}
  return ''.join(c for i,c in enumerate(o.data.body) if i in visible)
 finally:o.to_mesh_clear()
strips=list(s.sequence_editor.strips)
assert len(strips)==1 and strips[0].type=='SOUND' and strips[0].frame_final_duration==856
assert strips[0].frame_start==169 and not strips[0].mute
hero=b.data.objects['X-001   /   Z lift']
def visible(name):return not b.data.objects[name].hide_render
for f in range(169,1025):
 s.frame_set(f)
 if f in (680,700,831,965):
  assert .20<s.render.motion_blur_shutter<.51
  assert s.camera.data.dof.focus_distance>30
 if f in (672,673,770,771):assert s.render.motion_blur_shutter<.03
 if f==900:assert s.render.motion_blur_shutter<.1
 assert all(visible(txt)==(a<=f<=z) for a,z,txt in captions)
 if f in (170,178,187):
  assert visible_letters('ACCESS PERMISSION REQUIRED')=={170:'A',178:'ACCESSPERMIS',187:'ACCESSPERMISSIONREQUIRED'}[f]
 if f in (455,479,485):
  assert visible_letters('START PROCESSING...')=='STARTPROCESSING'+{455:'...',479:'',485:'.'}[f]
 if f==330:assert visible_letters('ID CONFIRMED : JOYCE MOORE')=='IDCONFIRMED:JOYCE'
 if f in (333,334,338):
  assert visible_letters('ID CONFIRMED : JOYCE MOORE')=='IDCONFIRMED:JOYCE'+{333:'MO',334:'MOO',338:'MOORE'}[f]
 if f==521:spacing=s.objects['PERMISSION AUTHORIZED'].data.space_character
 if f==545:assert s.objects['PERMISSION AUTHORIZED'].data.space_character<spacing
 if f in (765,773,775,776):
  assert visible_letters('FILE NUMBER: X-001')=={765:'FI',773:'FILENUMBER:X',775:'FILENUMBER:X-00',776:'FILENUMBER:X-001'}[f]
 if f==867:assert visible_letters('CONFIDENTIALITY:')=='CONFIDENTIALITY:'
 if f==903:assert visible_letters('BUSINESS USE')=='BUSINESSUSE'
 if f>=673:
  assert abs(hero.location.x)+abs(hero.location.y)<1e-6
  assert abs(s.camera.data.lens*b.data.objects['Screen • 1920 x 1080'].scale.x-0.075)<1e-5
  assert visible('Frosted sleeve')==(f>=771)
  assert visible('Lower trace')==(856<=f<=971)
  assert visible('Rotor')==(f>=771)
 if f in [169,355,512,650,696,789,860,900,980,1000,1024]:
  print('FRAME',f,'visible',sum(not o.hide_render for o in s.objects),'lens',round(s.camera.data.lens,3),'Z',round(hero.location.z,4))
# Test real text edits in memory, including a new Chinese character.
for f,name,insert in [(650,'WELCOME TO','A'),(900,'保密性：一般商业用途','档'),(1000,'NO.001','2')]:
 s.frame_set(f)
 o=s.objects[name]
 b.context.view_layer.objects.active=o
 o.select_set(True)
 initial=o.data.body
 b.ops.object.mode_set(mode='EDIT')
 b.ops.font.text_insert(text=insert)
 b.ops.object.mode_set(mode='OBJECT')
 assert len(o.data.body)==len(initial)+1 and insert in o.data.body and o.type=='FONT'
 o.data.body=initial
 o.select_set(False)
print('AUDIT OK',len(b.data.actions),'actions',len(b.data.images),'images',len(b.data.sounds),'sound',len(b.data.objects),'objects')
