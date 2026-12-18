"""Build or read back the offline edit from its 15 local movements. Blender 5.3."""
from pathlib import Path
import bpy,sys,os,json
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'Watch'
OUT=D/'Timeline.blend'
CHECK=D/'checks'/'timeline'
CHECK.mkdir(exist_ok=True,parents=True)
chapter=['Snowfield','Flight and paper','Banner','Opening','Crown','Snow and footsteps','Knots','Letter','Vow','Ravens','Embers','Siege','Ruin','Valley','Evening']
marks=[(96,'Blade'),(224,'Change of angle'),(300,'Footfall'),(352,'Heel in snow'),(362,'Lift'),(402,'Transition'),(450,'Sky and fringe'),(487,'Hold and ink'),(490,'Wind'),(605,'Flight'),(746,'Embers'),(822,'Red through fire'),(1106,'Arch'),(1901,'Crown flash'),(1922,'Second flash'),(2444,'Support'),(2463,'Step'),(2855,'Knot'),(3502,'Double exposure'),(3881,'Wings'),(4085,'Wall'),(4518,'Ink'),(4714,'Fall'),(4968,'Camera key'),(5114,'Scroll'),(5297,'Focus'),(5377,'Dusk'),(5625,'Black'),(5697,'Card'),(5771,'Notice'),(5820,'Out')]
def settings():
 s=bpy.context.scene
 s.name='A Necessary Message · Edit 09'
 s.frame_start=0;s.frame_end=5820
 r=s.render
 r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
 r.fps=25;r.fps_base=1.;r.use_sequencer=True
 s.view_settings.view_transform='Standard'
 s.sequencer_colorspace_settings.name='sRGB'
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
 r.filepath='//scratch/edit_'
 s.sync_mode='AUDIO_SYNC'
 s['Global time']='25 FPS   |   First 0   |   Last 5820'
 return s
def sequence():
 for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
 bpy.context.preferences.filepaths.save_version=0
 s=settings()
 v=s.sequence_editor_create()
 data=(D/'cuts.js').read_text('utf8')
 guide=json.loads(data[data.index('{'):data.rindex('}')+1])
 score=v.strips.new_sound('Score  |  48 kHz Stereo',str(D/'Score.wav'),1,0)
 score.frame_final_end=5821
 score.sound.filepath='//Score.wav'
 for i,(a,b,label) in enumerate(guide['sections']):
  file=D/f'Movement_{a:04d}_{b:04d}.mp4' if i else ROOT/'S01/Snowfield_01.mp4'
  name=f'{i+1:02d}  {chapter[i]}'
  strip=v.strips.new_movie(name,str(file),2,a)
  strip.filepath='//'+os.path.relpath(file,D).replace(chr(92),'/')
  strip.frame_final_end=b
  strip.select=False
  s.timeline_markers.new(name,frame=a)
  print(strip.name,a,strip.frame_duration,strip.frame_final_duration,strip.filepath,flush=True)
  if strip.frame_final_duration!=b-a:raise ValueError((a,b))
  if hasattr(strip,'color_tag'):strip.color_tag='COLOR_0'+str([5,6,7,4,3,2,8][i%7])
  if not i:v.active_strip=strip;strip.select=True
 score.select=False
 if hasattr(score,'show_waveform'):score.show_waveform=True
 for n,tag in marks:s.timeline_markers.new(tag,frame=n)
 try:
  layout=bpy.data.screens['Layout']
  area=max(layout.areas,key=lambda a:a.width*a.height)
  area.type='SEQUENCE_EDITOR'
  space=area.spaces.active
  space.view_type='SEQUENCER_PREVIEW'
  space.show_region_ui=False
  if hasattr(space,'show_seconds'):space.show_seconds=True
  if hasattr(space,'show_markers'):space.show_markers=True
  print('Editor',area.type,space.view_type,flush=True)
 except Exception as ex:print('Workspace warning',ex,flush=True)
 s.frame_set(487)
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT),relative_remap=False,compress=True)
def inspect(ns):
 s=bpy.context.scene;v=s.sequence_editor
 movies=sorted([o for o in v.strips if o.type=='MOVIE'],key=lambda o:o.frame_final_start)
 audio=[o for o in v.strips if o.type=='SOUND']
 assert len(movies)==15 and len(audio)==1
 assert all(a.frame_final_end==b.frame_final_start for a,b in zip(movies,movies[1:]))
 assert movies[0].frame_final_start==0 and movies[-1].frame_final_end==5821
 assert audio[0].frame_final_end==5821 and audio[0].frame_final_start==0
 assert Path(bpy.path.abspath(audio[0].sound.filepath)).is_file()
 assert all(Path(bpy.path.abspath(o.filepath)).is_file() for o in movies)
 print('PASS',len(movies),'pictures +',len(audio),'sound',len(s.timeline_markers),'markers',flush=True)
 for t in ns:
  s.frame_set(t)
  s.render.filepath=str(CHECK/f't{t:04}.png')
  bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 if 'check' in args:inspect([int(k) for k in args[1:]])
 else:sequence()
