"""Open the actual full edit. Verify its internal assets, coverage and F12 paths."""
import bpy as b
import sys, os, json, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import ROOT,CUTS,MASTER,DURATION,ranges,shot_at
os.chdir(ROOT)
args=sys.argv[sys.argv.index('--')+1:]
s=b.context.scene
assert s.name==MASTER and s.render.use_sequencer
assert (s.frame_start,s.frame_end,s.render.fps)==(0,DURATION-1,25)
assert len(b.data.scenes)==len(CUTS)+1
assert not b.data.movieclips and not b.data.libraries
items=[i for i in (*b.data.images,*b.data.fonts,*b.data.sounds) if getattr(i,'filepath','') not in ('','<builtin>')]
assert all(i.packed_file for i in items)
assert all(i.source=='FILE' for i in b.data.images if i.filepath)
seq=list(s.sequence_editor.strips)
assert all(v.type in ('SCENE','SOUND') for v in seq)
assert not any(sc.sequence_editor for sc in b.data.scenes if sc!=s)
audio=[i for i in seq if i.type=='SOUND']
if s.get('study_silent'):
    assert not audio and not b.data.sounds
else:
    assert len(audio)==1 and audio[0].frame_final_start==0 and audio[0].frame_final_end==DURATION
for f in range(DURATION):
    current=sorted(v.scene['shot_key'] for v in seq if v.channel in (2,3,4) and v.frame_final_start<=f<v.frame_final_end)
    assert current and current==sorted(shot_at(f)),(f,current)
    visible=[v for v in seq if v.channel in (2,3,4) and v.frame_final_start<=f<v.frame_final_end]
    assert max(visible,key=lambda i:i.channel).scene['shot_key']==shot_at(f)[-1],f
out=ROOT/'review/full'
out.mkdir(exist_ok=True,parents=True)
data={'blender':b.app.version_string,'frames':DURATION,'fps':25,
      'file':Path(b.data.filepath).name,'scenes':len(b.data.scenes),'objects':len(b.data.objects),
      'fonts':len([i for i in b.data.fonts if i.filepath!='<builtin>']),
      'editable_texts':len([i for i in b.data.objects if i.type=='FONT']),
      'packed':len(items),'movie_or_sequence_inputs':0,'source_audio_tracks':len(audio),
      'strips':len(seq),'shots':{}}
for name,(lo,hi,title) in CUTS.items():
    scene=b.data.scenes[title]
    assert scene.camera and scene.frame_start==lo and scene.frame_end==hi
    data['shots'][name]=dict(frames=[lo,hi],name=title,objects=len(scene.objects),
          font_objects=sum(o.type=='FONT' for o in scene.objects),motion_blur=scene.render.use_motion_blur,
          camera=scene.camera.name,collections=[c.name for c in scene.collection.children])
def reflected_motion(scene):
    origin=b.context.window.scene
    start=scene.frame_current
    result=[]
    try:
        b.context.window.scene=scene
        # A shot appended to the VSE may have no active dependency graph
        # until a view layer is first requested in background mode.
        b.context.evaluated_depsgraph_get()
        film=next(o for o in scene.objects if o.name.startswith('Conductive filament'))
        image=next(o for o in scene.objects if o.name.startswith('Mirror of the filament'))
        last=None
        for f in [3098,3111,3160,3225,3305]:
            scene.frame_set(f)
            dg=b.context.evaluated_depsgraph_get()
            main,copy=(ob.evaluated_get(dg) for ob in (film,image))
            assert not copy.hide_render and not main.hide_render,(f,main.hide_render,copy.hide_render)
            a=main.matrix_local.to_3x3().normalized()
            z=copy.matrix_local.to_3x3().normalized()
            def error(a,z):return max(abs(a[j][i]-z[j][i]) for j in range(3) for i in range(3))
            mismatch=error(a,z)
            step=error(last,z) if last is not None else None
            assert mismatch<1e-5 and (step is None or step>.01),(f,mismatch,step)
            result.append(dict(frame=f,local_basis_error=mismatch,change=step))
            last=z.copy()
    finally:
        scene.frame_set(start)
        b.context.window.scene=origin
    return result
data['shots']['energy']['reflected_rotation']=reflected_motion(b.data.scenes[CUTS['energy'][2]])
print('AUDIT', {k:q for k,q in data.items() if k!='shots'},flush=True)
(out/'Blender.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
if args:
    pref=b.context.preferences.addons['cycles'].preferences
    try:
        pref.compute_device_type='OPTIX';pref.get_devices()
        for d in pref.devices:d.use=d.type=='OPTIX'
        gpu=any(d.use for d in pref.devices)
    except Exception:gpu=False
    path=ROOT/'cache'/'F12'
    path.mkdir(parents=True,exist_ok=True)
    for scene in b.data.scenes:
        scene.cycles.device='GPU' if gpu else 'CPU'
    for f in ranges(args[0]):
        s.frame_set(f)
        dest=path/f'{f:04d}.png'
        s.render.filepath=str(dest)
        t=time.monotonic()
        b.ops.render.render(write_still=True,scene=s.name)
        print('F12',f,round(time.monotonic()-t,2),dest.stat().st_size,flush=True)
