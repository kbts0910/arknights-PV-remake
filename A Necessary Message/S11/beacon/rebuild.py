"""Rebuild all paint, change the cameras/fades, or validate an existing sheet."""
from pathlib import Path
import subprocess,sys,os,argparse
D=Path(__file__).resolve().parent
BASE=D.parents[1]
env=os.environ.copy()
env['PYTHONPATH']=os.pathsep.join([str(BASE/'.tools'),str(BASE)])
env['PYTHONUTF8']='1'
env['PYTHONDONTWRITEBYTECODE']='1'

def run(module,*args):
 print('---',module,*args,flush=True)
 subprocess.run([sys.executable,'-u',str(D/(module+'.py')),*args],cwd=BASE,env=env,check=True)

def main():
 cli=argparse.ArgumentParser(description=__doc__)
 mode=cli.add_mutually_exclusive_group()
 mode.add_argument('--check',action='store_true',help='Check files, timings, held poses and the final links')
 mode.add_argument('--mix',action='store_true',help='Apply camera.json and dissolve.json to the existing planes')
 mode.add_argument('--review',action='store_true',help='Relink existing layers and update the comparison boards')
 args=cli.parse_args()
 run('camera')
 if args.check:
  run('assembly','--check')
  return
 (D/'review').mkdir(exist_ok=True)
 if not (args.mix or args.review):
  for m in ['lens','clouds','heavens','air','wall','planes','bronze','relief','burn','border','flare','grade']:run(m)
 if not args.review:run('cross')
 run('assembly')
 run('proof')
if __name__=='__main__':main()
