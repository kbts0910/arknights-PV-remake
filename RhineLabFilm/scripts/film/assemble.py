"""Append editable Blender scenes. Master VSE contains only cameras and sound."""
from pathlib import Path
import bpy as b
import sys, os, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import ROOT, CUTS, SHOTS, strips, MASTER, FPS, DURATION, DISSOLVE
os.chdir(ROOT)
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.name=MASTER
s.frame_start=0
s.frame_end=DURATION-1
s.render.fps=FPS
s.render.fps_base=1
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.use_sequencer=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.filepath='//cache/edit/'
s.render.engine='CYCLES'
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.sequencer_colorspace_settings.name='sRGB'
s.sync_mode='AUDIO_SYNC'
s['source_frame']= '00:00:00:00 – 00:05:18:18   /   25 fps'
s['finishing']='python scripts/full.py --render-only'
s['sound']='reference/source.mp4 • stream 0:a:0 • 48 kHz • 00:00:00:00'
editor=s.sequence_editor_create()
editor.use_prefetch=False
sound=editor.strips.new_sound('访问  •  原片音轨',str(ROOT/'assets/film/original.wav'),1,0)
sound.show_waveform=True
sound.select=False
clips={}
def fetch(key):
    file=ROOT/('Visit.blend' if key=='visit' and '--segment' not in sys.argv else f'cache/segments/{key}.blend')
    a,z,title=CUTS[key]
    with b.data.libraries.load(str(file),link=False) as (src,dst):
        assert title in src.scenes,(title,src.scenes)
        dst.scenes=[title]
    sc=dst.scenes[0]
    assert sc.name==title and (sc.frame_start,sc.frame_end)==(a,z)
    if sc.sequence_editor:sc.sequence_editor_clear()
    sc['shot_key']=key
    sc.render.use_sequencer=False
    sc.render.filepath='//cache/edit/'+key+'/'
    # Keep the master responsive to cuts across scenes. Only the plates
    # renderer retains the BVH for the length of a shot.
    sc.render.use_persistent_data=False
    sc.cycles.device='GPU'
    clips[key]=sc
    print('SCENE',key,sc.name,len(sc.objects),flush=True)
    return sc

for k,(a,z,title) in CUTS.items():
    sc=fetch(k)
    lane={'bound':3,'ink':3,'emblem':4,'os':5,'dialogue':6}.get(k,2)
    gates=strips(k) if k!='os' else [(1025,1488),(1501,5208),(5460,6139),(6145,6635),(7663,7824)]
    for i,(first,last) in enumerate(gates):
        name=title+(f' / {i+1}' if len(gates)>1 else '')
        item=editor.strips.new_scene(name,sc,lane,a)
        item.scene_input='CAMERA'
        item.frame_offset_start=first-a
        item.frame_offset_end=z-last
        item.blend_type='ALPHA_OVER' if k in ('ink','bound','emblem','os','dialogue') else 'REPLACE'
        item.color_tag='COLOR_'+str({'bound':2,'os':6,'dialogue':5,'ink':1,'incident':1,'visit':3,
                                    'interface':8,'warning':8,'transfer':1}.get(k,4)).zfill(2)
        item.select=False
        if k in DISSOLVE:
            for f,q in DISSOLVE[k]:
                if first<=f<=last:
                    item.blend_alpha=q
                    item.keyframe_insert(data_path='blend_alpha',frame=f)
        assert (item.channel,item.frame_final_start,item.frame_final_end)==(lane,first,last+1),(k,item.channel,item.frame_start,item.frame_final_start,item.frame_final_end)
        if k in SHOTS:s.timeline_markers.new(name.replace('  •  ',' '),frame=first)
for fcurve in s.animation_data.action.fcurves:
    for pt in fcurve.keyframe_points:pt.interpolation='LINEAR'
for i,label in enumerate(['原声 · Stereo','主画面 · Cameras','叠化 · Dissolves','标志 · Emblem','角标 · Analysis OS','字幕 · Dialogue'],1):
    editor.channels[i].name=label
# Fold only identical resources. Two image usages with different colour
# interpretations require two distinct data-blocks.
def unique(seq):
    seen={}
    for it in list(seq):
        if not it.filepath or it.filepath=='<builtin>':continue
        path=Path(b.path.abspath(it.filepath)).resolve()
        if not path.is_file():
            raise FileNotFoundError(f'{it.name} {it.filepath} {path}')
        assert path.is_relative_to(ROOT/'assets'),path
        ident=(path,getattr(getattr(it,'colorspace_settings',None),'name',''),getattr(it,'alpha_mode',''))
        if ident in seen:it.user_remap(seen[ident])
        else:seen[ident]=it
unique(b.data.images)
unique(b.data.fonts)
b.data.orphans_purge(do_recursive=True)
assert len(b.data.scenes)==len(CUTS)+1
# Blender leaves an empty Library datablock for every append.
assert not any(x.library for x in b.data.user_map())
for lib in list(b.data.libraries):b.data.libraries.remove(lib)
assert not b.data.movieclips and not b.data.libraries
assert all(im.source not in ('MOVIE','SEQUENCE') for im in b.data.images)
assert all(v.type in ('SCENE','SOUND') for v in editor.strips)
b.ops.file.pack_all()
for item in [*b.data.images,*b.data.fonts,*b.data.sounds]:
    if item.filepath and item.filepath!='<builtin>':assert item.packed_file,item.name
notes=b.data.texts.new('00    从这里开始   /   READ ME')
notes.write("""莱茵生命：访问    •    25 fps   /   1920 × 1080

00  是总剪辑。所有镜头均由场景条调用实际相机，按源帧号排列。
在窗口上方的场景选择器切换镜头，在 Modeling 工作区编辑物件。
字幕在 23，右下及左上角标在 22。启动段文字在 VISIT / X-001。
F12 用于检查当前镜头和剪辑。工程已打包字体、材质、立绘和声音。
最终放映版另经 scripts/film/grade.py 处理镜头色散、扫描、闪屏和颗粒。
保存编辑后在项目根目录执行 python scripts/full.py --render-only 重新出片。
原声来自用户提供的 reference/source.mp4 第一条音轨。仅供本地制作。

""")
for key,(first,last,label) in CUTS.items():
    notes.write(f'{first:04d}  –  {last:04d}      {label}\n')
for screen in b.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        if screen==b.context.screen:
            area.type='SEQUENCE_EDITOR'
            sp=area.spaces.active
            sp.view_type='SEQUENCER_PREVIEW'
            sp.proxy_render_size='PROXY_25'
            sp.show_region_ui=False
            sp.show_seconds=True
            sp.use_zoom_to_fit=True
        else:
            sp=area.spaces.active
            sp.region_3d.view_perspective='CAMERA'
            sp.shading.color_type='MATERIAL'
            sp.shading.light='FLAT'
            sp.clip_end=50000
            sp.clip_start=.1
            sp.overlay.show_overlays=False
s.frame_set(3270)
b.context.preferences.filepaths.save_version=0
print('Full',len(b.data.scenes),len(b.data.objects),len(b.data.images),len(b.data.fonts),len(b.data.sounds),flush=True)
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'Visit-Full.blend'),compress=True)
