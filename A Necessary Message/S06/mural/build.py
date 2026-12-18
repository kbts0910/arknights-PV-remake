"""Rebuild an editable stage. Run from D:/remake/A Necessary Message.

    python S06/mural/build.py --list
    python S06/mural/build.py --from-step draw
"""
import argparse,subprocess,sys,os
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
KEYS=['Hilt','Silk','Sight','Song']
RUNS=KEYS[:3]+['Song 2316 2364','Song 2365 2415']
OPTICS=[
 ('Hilt',2147,2176),('Hilt',2177,2204),('Silk',2205,2232),('Silk',2233,2258),
 ('Sight',2259,2287),('Sight',2288,2315),('Song',2316,2340),('Song',2341,2368),('Song',2369,2393)]
def each(name,groups=KEYS):return [name+'.py '+k for k in groups]
WORK={
 'camera':['cross.py']+each('measure',RUNS)+['camera.py'],
 'curl':['select_art.py Hilt Silk','select_art.py Sight Song']+each('mesh',RUNS)+['mesh.py merge'],
 'register':each('lettering')+['stencil.py Sight','stencil.py Song']+each('tone'),
 'atlas':each('pigment')+['glimpses.py','retouch.py','atlas.py'],
 'paper':['flakes.py','paper.py'],
 'masks':each('typeproof')+['counter.py','ring.py'],
 'draw':each('body'),
 'title':['lead.py','slur.py','emblem.py','lights.py','assemble.py'],
 'optical':['optical.py %s %d %d'%(k,i,j) for k,i,j in OPTICS]+['optical.py merge'],
 'blender':['plates.py %d %d'%(i,2415 if j==2393 else j) for k,i,j in OPTICS]+['plates.py'],
 'review':each('check')+['validate.py']}
def run():
 p=argparse.ArgumentParser()
 p.add_argument('--list',action='store_true')
 p.add_argument('--from-step',choices=WORK,default='camera')
 p.add_argument('--through',choices=WORK,default='review')
 args=p.parse_args()
 order=list(WORK);span=order[order.index(args.from_step):order.index(args.through)+1]
 if not span:raise ValueError('Empty build range')
 env=os.environ.copy()
 env['PYTHONPATH']=os.pathsep.join([str(ROOT/'.tools'),str(ROOT),env.get('PYTHONPATH','')])
 env.update(PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1')
 for stage in span:
  print('===',stage,'===',flush=True)
  for command in WORK[stage]:
   print(command,flush=True)
   if args.list:continue
   script,*options=command.split()
   subprocess.run([sys.executable,'-u',str(D/script),*options],cwd=ROOT,env=env,check=True)
if __name__=='__main__':run()
