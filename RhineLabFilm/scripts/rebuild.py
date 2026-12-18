"""One-command local rebuild on the production Windows workstation."""
import json,argparse,os,sys,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
exe=os.environ.get('BLENDER_EXE','blender')
arg=argparse.ArgumentParser()
arg.add_argument('--blender',default=exe)
arg.add_argument('--render-only',action='store_true',help='Use the edited Visit.blend without replacing it')
arg.add_argument('--build-only',action='store_true',help='Stop after saving Visit.blend')
arg.add_argument('--resume',action='store_true',help='Use only for an interrupted run with the same scene and settings')
opt=arg.parse_args()
for d in ('cache','renders','review'):Path(d).mkdir(exist_ok=True)
def py(name):subprocess.run([sys.executable,'scripts/'+name+'.py'],check=True)
def blender(name,*args,scene=None):
 cmd=[opt.blender,'-b','--factory-startup']
 if scene:cmd.append(scene)
 cmd+=['--python-exit-code','1','-P','scripts/'+name+'.py','--',*args]
 log=Path('cache')/(name+('_'+args[0] if args else '')+'.log')
 print('Blender',name,*args,'>',log,flush=True)
 with log.open('wb') as file:subprocess.run(cmd,stdout=file,stderr=subprocess.STDOUT,check=True)
if not opt.render_only:
 for name in ['audio','prepare','optics','array_maps','camera']:py(name)
 blender('build')
if opt.build_only:sys.exit()
if not Path('assets/visit.wav').exists():py('audio')
cues=','.join(str(a) for a,_,_ in json.loads(Path('assets/captions.json').read_text('utf8')))
for folder,samples,ran in [('captions','96',cues),('shot','36','169-672'),('stage','24','673-1024'),('hud','48','673-727,741,746,751,764-776,820-834,847,857-868,893-903,926,937-944,953,971,990')]:
 blender('render',folder,samples,ran,'100','resume' if opt.resume else 'replace',scene='Visit.blend')
py('finish')
py('review')
