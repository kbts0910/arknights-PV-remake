"""Read the evaluated feature. Render an in-memory edit and capture projection matrices."""
from pathlib import Path
import bpy as b
import numpy as np,json
root=Path(__file__).resolve().parents[2]
out=root/'cache/essay'
out.mkdir(parents=True,exist_ok=True)
s=b.data.scenes['VISIT   /   X-001']
b.context.window.scene=s
p=b.context.preferences.addons['cycles'].preferences
s.cycles.device='CPU'
try:
    p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in p.devices):s.cycles.device='GPU'
except Exception:pass
s.cycles.samples=24
s.render.use_compositing=False
s.render.use_sequencer=False
s.view_layers['Edit'].use=True
b.context.window.view_layer=s.view_layers['Edit']
for name in ('Plate','Captions'):s.view_layers[name].use=False
for c in s.collection.children:
    if c.name.startswith('08'):c.hide_render=True
s.frame_set(349)
txt=s.objects['ID CONFIRMED : JOYCE MOORE'].data
for index,body in enumerate([txt.body,'ID CONFIRMED : RHINE STAFF']):
    if index:
        assert len(body)==len(txt.body)
        txt.body=body
        for j,slot in enumerate(txt.body_format):slot.material_index=j
    s.render.filepath=str(out/f'type{index}.png')
    b.ops.render.render(write_still=True,scene=s.name)
s=next(sc for sc in b.data.scenes if sc.get('shot_key')=='bound')
b.context.window.scene=s
obs=[next(o for o in s.objects if o.name.startswith('Cartridge • %03d'%j)) for j in range(142)]
cam,objects,shutters=[],[],[]
for f in range(5176,5601):
    s.frame_set(f)
    deps=b.context.evaluated_depsgraph_get()
    c=s.camera.evaluated_get(deps)
    m=c.calc_matrix_camera(deps,x=1920,y=1080) @ c.matrix_world.inverted()
    cam.append(np.array(m))
    shutters.append(s.evaluated_get(deps).render.motion_blur_shutter)
    if f>=5342:
        objects.append([np.array(o.evaluated_get(deps).matrix_world) for o in obs])
np.savez_compressed(out/'motion.npz',cam=cam,objects=objects,shutters=shutters)
print('DATA',len(objects),cam[-1],np.max(np.abs(cam[5416-5176]-cam[-1])))
