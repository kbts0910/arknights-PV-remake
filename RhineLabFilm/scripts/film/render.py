"""Render shot cameras directly from scene files or the assembled feature."""
from pathlib import Path
import bpy as b, sys,os,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import ROOT as root, CUTS, ids, ranges, sample_count
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:]
p=b.context.preferences.addons['cycles'].preferences
gpu=False
if '--cpu' not in args:
 try:
  p.compute_device_type='OPTIX';p.get_devices()
  for d in p.devices:d.use=d.type=='OPTIX'
  gpu=any(d.use for d in p.devices)
 except Exception as exc:print(exc)
keys=args[0].split(',');spec=args[1];scale=int(args[2]);samples=int(args[3])
dest=root/'cache'/args[4]
for name in keys:
 a,z,title=CUTS['transfer' if name.startswith('transfer_') else name]
 s=b.data.scenes[title]
 b.context.window.scene=s
 r=s.render
 # The multi-layer specimens exchange collections (and hence material
 # slots) between exposures. Rebuild the Cycles scene for each frame.
 r.use_persistent_data=not bool(s.get('optical_composite',False))
 r.use_sequencer=False;r.use_compositing=bool(s.get('optical_composite',False))
 r.resolution_percentage=scale
 r.image_settings.file_format='PNG';r.image_settings.compression=5
 s.cycles.device='GPU' if gpu else 'CPU'
 if name.startswith('transfer_'):
  upper=name=='transfer_type'
  for c in s.collection.children:
   if not c.name.startswith('00 '):c.hide_render=upper!=c.name.startswith('08    Incident overlay')
  r.film_transparent=upper
  if upper:r.image_settings.color_mode='RGBA';r.use_motion_blur=False
 if name=='dialogue':
  # Narrow film gate for the high-sample type mask.
  r.use_border=True;r.use_crop_to_border=True
  r.border_min_x=.125;r.border_max_x=.875;r.border_min_y=0;r.border_max_y=1/12
 folder=dest/name;folder.mkdir(exist_ok=True,parents=True)
 b.context.view_layer.update()
 if spec=='cues':frames=ids(name)
 elif spec=='all':frames=range(a,z+1)
 else:frames=ranges(spec)
 for f in frames:
  assert a<=f<=z,(name,f)
  path=folder/f'{f:04d}.png'
  if 'resume' in args and path.exists() and path.stat().st_size>512:continue
  s.frame_set(f)
  # Read the animated shutter after switching from the master scene.
  # bpy's original Scene can still hold the saved frame's exposure.
  if r.use_motion_blur:
   r.motion_blur_shutter=s.evaluated_get(b.context.evaluated_depsgraph_get()).render.motion_blur_shutter
  s.cycles.samples=samples or sample_count(name,f)
  staged=path.with_suffix('.writing.png')
  r.filepath=str(staged)
  start=time.perf_counter()
  b.ops.render.render(write_still=True,scene=s.name)
  with staged.open('rb') as png:
   png.seek(-8,2)
   assert png.read(4)==b'IEND',staged
  os.replace(staged,path)
  print('FRAME',name,f,round(time.perf_counter()-start,3),flush=True)
