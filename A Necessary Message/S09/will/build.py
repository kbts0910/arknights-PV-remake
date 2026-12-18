"""Run from the project with Python, NumPy, OpenCV and Studio on the search path."""
from pathlib import Path
import argparse,os,subprocess,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GROUPS=[
 ('camera',['source.py','camera.py','rail.py 3549 3604','rail.py 3605 3657','rail.py']),
 ('light',['tint.py 3549 3604','tint.py 3605 3661','veils.py','atlas.py','paper.py']),
 ('artists',['specks.py','painting.py','stains.py']),
 ('type',['point.py','lettering.py','pen.py','phrase.py']),
 ('plan',['validate.py build']),
 ('review',['validate.py verify 3549 3587','validate.py verify 3588 3627','validate.py verify 3628 3667','measure.py'])]
def main():
 arg=argparse.ArgumentParser(description=__doc__)
 arg.add_argument('--from-step',choices=[q for q,_ in GROUPS],default='measure')
 arg.add_argument('--layout-only',action='store_true')
 arg.add_argument('--skip-review',action='store_true')
 arg.add_argument('--with-letters',action='store_true',help='also export and check the optional letter rig')
 cfg=arg.parse_args()
 env=os.environ.copy()
 env['PYTHONUTF8']='1'
 env['OPENBLAS_NUM_THREADS']='1'
 env['PYTHONPATH']=os.pathsep.join([str(ROOT/'.tools'),str(ROOT),env.get('PYTHONPATH','')])
 def run(command):
  name,*params=command.split()
  print('>>>',command,flush=True)
  subprocess.run([sys.executable,'-u',str(HERE/name),*params],cwd=ROOT,env=env,check=True)
 if cfg.layout_only:run('validate.py build');return
 active=False
 for key,steps in GROUPS:
  if key==cfg.from_step:active=True
  if not active or (key=='review' and cfg.skip_review):continue
  for line in steps:run(line)
 if cfg.with_letters:run('letters.py')
if __name__=='__main__':main()
