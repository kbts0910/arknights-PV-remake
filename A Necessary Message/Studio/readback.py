"""Open each project in read-only fashion, with embedded scripts disabled.
Use a separate Blender for each file to release packed drawings promptly."""
from pathlib import Path
import sys,json,subprocess as sp,time
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'Session08'
RESULT=ROOT/'Watch'/'checks'/'scenes'
def inspect():
 import bpy
 p=Path(bpy.data.filepath)
 name=p.stem
 rows=[]
 for sc in bpy.data.scenes:
  r=sc.render
  rows.append(dict(name=sc.name,start=sc.frame_start,end=sc.frame_end,rate=r.fps/r.fps_base,size=[r.resolution_x,r.resolution_y],camera=sc.camera.name if sc.camera else None,objects=len(sc.objects),markers=len(sc.timeline_markers)))
 imgs=[i for i in bpy.data.images if i.source in ('FILE','TILED','MOVIE','SEQUENCE')]
 missing=[];loose=[]
 for i in imgs:
  if i.packed_file is not None:continue
  loose.append(i.name)
  if not Path(bpy.path.abspath(i.filepath)).exists():missing.append(i.name)
 d=dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,scenes=rows,images=len(imgs),packed=len(imgs)-len(loose),loose=loose,missing=missing,meshes=len(bpy.data.meshes),materials=len(bpy.data.materials),actions=len(bpy.data.actions))
 (RESULT/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
 print('READBACK',d['path'],rows[0],len(imgs),'images,',len(loose),'loose,',len(missing),'missing',flush=True)
 assert not missing
 assert rows and all(q['camera'] and q['objects']>0 for q in rows)
def main():
 RESULT.mkdir(exist_ok=True,parents=True)
 files=sorted(ROOT.glob('S[01][0-9]/*.blend'))
 sel=sys.argv[1:]
 if sel:files=[f for f in files if f.stem in sel]
 bad=[]
 for f in files:
  begin=time.time()
  log=LOG/('read_'+f.stem+'.log')
  print('Opening',f.name,flush=True)
  with open(log,'w') as out:
   r=sp.run([r'E:\blender\blender.exe','-b','--factory-startup','--disable-autoexec','--threads','3',str(f),'--python-exit-code','1','--python',str(Path(__file__).resolve()),'--','readback'],cwd=ROOT,stdout=out,stderr=sp.STDOUT)
  if r.returncode:bad.append(f.name)
  for line in log.read_text('utf8',errors='replace').splitlines():
   if line.startswith('READBACK'):print(line,flush=True)
  print(f.name,round(time.time()-begin,2),r.returncode,flush=True)
 if bad:raise RuntimeError(bad)
 print('Completed',len(files),flush=True)
if __name__=='__main__':
 if 'readback' in sys.argv:inspect()
 else:main()
