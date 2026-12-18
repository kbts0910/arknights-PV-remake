import bpy as b,sys,os,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root)
s=b.data.scenes['VISIT   /   X-001']
b.context.window.scene=s
s.render.use_persistent_data=True
p=b.context.preferences.addons['cycles'].preferences
s.cycles.device='CPU'
try:
 p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except Exception as e:print(e)
args=sys.argv[sys.argv.index('--')+1:]
folder,samples,frames=args[:3]
s.cycles.samples=int(samples)
# The movie grades the plate before adding ungraded subtitles. F12 uses
# the equivalent live node graph, with no external frame dependencies.
s.render.use_compositing=False
s.view_layers['Edit'].use=True
b.context.window.view_layer=s.view_layers['Edit']
for layer in ('Plate','Captions'):s.view_layers[layer].use=False
s.render.film_transparent=False
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.35
if folder=='captions':
 for c in s.collection.children:
  if int(c.name[:2]) not in (0,8):c.hide_render=True
 s.render.film_transparent=True
 s.render.image_settings.color_mode='RGBA'
 s.cycles.pixel_filter_type='BOX'
else:
 for c in s.collection.children:
  if c.name.startswith('08'):c.hide_render=True
if folder in ('hud','shot','captions','instant'):s.render.use_motion_blur=False
if folder in ('hud','shot','captions'):s.camera.data.dof.use_dof=False
if folder in ('hud','stage','instant'):
 for c in s.collection.children:
  group=int(c.name[:2])
  if group!=0 and (group>=9)==(folder=='hud'):c.hide_render=True
 if folder=='hud':
  s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
s.render.resolution_percentage=int(args[3]) if len(args)>3 else 100
path=root/'cache'/folder
if '--proof' in args:path=root/'cache/master-proof'/folder
path.mkdir(exist_ok=True,parents=True)
b.context.view_layer.update()
for ran in frames.split(','):
 n=list(map(int,ran.split('-')))
 for f in range(n[0],n[-1]+1):
  file=path/f'{f:04d}.png'
  if file.exists() and 'resume' in args:continue
  s.frame_set(f);s.render.filepath=str(file)
  # On background scene switches in Blender 4.5 the original Scene can
  # retain the saved shutter even when its evaluated ID has advanced.
  s.render.motion_blur_shutter=s.evaluated_get(b.context.evaluated_depsgraph_get()).render.motion_blur_shutter
  if folder in ('stage','instant'):
   s.cycles.samples=max(int(samples),48 if 674<=f<=708 or 730<=f<=750 or 819<=f<=844 or 951<=f<=978 else 24)
  t=time.time();b.ops.render.render(write_still=True,scene=s.name)
  print('SHOT',f,round(time.time()-t,3),flush=True)
