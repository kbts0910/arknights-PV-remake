"""Regenerate locally or verify the already-built exposure sheets."""
from pathlib import Path
import subprocess,sys,os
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
 if '--check' in sys.argv:
  run('assembly','--check')
  return
 (D/'review').mkdir(exist_ok=True)
 if '--review' not in sys.argv:
  for m in ['track','knots','guide','planes','glow','parallax','gust','flurry','wire','letterpress','melt','border']:run(m)
 run('assembly')
 run('rooms')
if __name__=='__main__':main()
