"""Run from the project with Python, NumPy, OpenCV and Studio on the search path."""
from pathlib import Path
import argparse,os,subprocess,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GROUPS=[
 ('measure',['source.py','probe.py','tack.py 3285 3335','tack.py 3336 3399']),
 ('print',['whispers.py','letters.py','punch.py','flood.py live','flood.py echo1','flood.py echo2','flood.py dust','inkmask.py']),
 ('paint',['glaze.py','reach.py','lift.py upper','lift.py sleeves','lift.py palm','ribbon.py']),
 ('proof',['develop.py live','develop.py echo1','develop.py echo2','develop.py dust','validate.py build']),
 ('review',['validate.py verify 3283 3339','validate.py verify 3340 3399','measure.py'])]
def main():
 arg=argparse.ArgumentParser(description=__doc__)
 arg.add_argument('--from-step',choices=[q for q,_ in GROUPS],default='measure')
 arg.add_argument('--layout-only',action='store_true')
 arg.add_argument('--skip-review',action='store_true')
 cfg=arg.parse_args()
 env=os.environ.copy()
 env['PYTHONUTF8']='1'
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
if __name__=='__main__':main()
