"""Regenerate the dark portrait and standard from project-local art only."""
from pathlib import Path
import argparse,sys,os,json,subprocess,struct
D=Path(__file__).resolve().parent
ROOT=D.parent.parent
R=D/'review'
sys.path[:0]=[str(ROOT),str(ROOT/'.tools')]
sys.dont_write_bytecode=True
from assemble import audit,merged
def run(name,*args):
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONPATH=os.pathsep.join([str(ROOT/'.tools'),str(ROOT)]))
 print(name,*args,flush=True)
 target=R/('Audit.log' if name=='review' else name+'.log')
 with target.open('w',encoding='utf8') as log:
  subprocess.run([sys.executable,'-u',str(D/(name+'.py')),*args],env=env,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
def check():
 for f in D.glob('*.py'):compile(f.read_text('utf8'),f.name,'exec')
 plan=merged(['layers'])
 audit(plan)
 paths={ROOT/p['file'] for p in plan}
 total=0
 for f in paths:
  with f.open('rb') as data:
   tag=data.read(26)
  assert tag[:8]==bytes.fromhex('89504e470d0a1a0a') and tag[12:16]==b'IHDR',f
  width,height=struct.unpack('>II',tag[16:24])
  assert width>0 and height>0 and tag[25] in (0,2,4,6),f
  total+=width*height
  if width>=1920 and height>=816:assert tag[25]==6,f
 assert all((D/'type'/(f+'.png')) in paths for f in ('SkyThe','SkyWord','SkyCaption'))
 print('Validated',len(paths),'project-local PNG assets and all timing boundaries.',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--check',action='store_true',help='check manifest and PNG headers only')
 p.add_argument('--measure',action='store_true',help='renew camera, colour, temporal and pole measurements')
 a=p.parse_args()
 if not a.check:
  R.mkdir(exist_ok=True)
  run('shared_type')
  scans={'motion':['previous.csv','travel.csv'],'scan':['beats.csv'],'exposure':['curves.npz','tone.csv'],'sky_fit':['sky.csv'],
         'fire_scan':['fire.csv'],'spear':['pins.csv']}
  for name,files in scans.items():
   if a.measure or any(not (R/f).is_file() for f in files):run(name)
  for mode in ['portrait','light','develop','lyrics','vow','brass']:run(mode)
  if a.measure or not (R/'perimeter.png').is_file():run('halo')
  for mode in ['atmosphere','loom']:run(mode)
  run('assemble','--standard')
  run('assemble')
  run('review','all')
 check()
