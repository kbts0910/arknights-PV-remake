"""Regenerate the seven sets independently or merge existing JSON components."""
from pathlib import Path
import subprocess,sys,os
HERE=Path(__file__).resolve().parent
prj=HERE.parents[1]
def execute(part,*args):
  print('====',part,flush=True)
  subprocess.run([sys.executable,str(HERE/(part+'.py')),*args],cwd=str(prj),check=True,
    env={**os.environ,'PYTHONPATH':str(prj/'.tools')+os.pathsep+os.environ.get('PYTHONPATH',''),'PYTHONUTF8':'1'})
if __name__=='__main__':
  if '--reuse' not in sys.argv:
    for part in ['lettering','paper','crest','snow','flock','swarm','patina']:execute(part)
  execute('proof',*(['--check'] if '--check' in sys.argv else []))
  if '--metrics' in sys.argv:execute('quality')
