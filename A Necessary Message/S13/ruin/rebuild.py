"""Repeat one or both reels of the nine-cut study from local source and measured controls."""
from pathlib import Path
import subprocess,sys,os,argparse
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def run(name,*args):
 print('run',name,*args,flush=True)
 env=os.environ.copy()
 env['PYTHONPATH']=os.pathsep.join((str(ROOT/'.tools'),str(ROOT),env.get('PYTHONPATH','')))
 env['PYTHONUTF8']='1'
 env['PYTHONDONTWRITEBYTECODE']='1'
 subprocess.run([sys.executable,'-B','-u',str(HERE/(name+'.py')),*args],cwd=ROOT,env=env,check=True)
def main():
 cfg=argparse.ArgumentParser(description=__doc__)
 action=cfg.add_mutually_exclusive_group()
 for mode in ('all','mix','check','review'):action.add_argument('--'+mode,action='store_true')
 cfg.add_argument('--reel',choices=['collapse','overhead'])
 args=cfg.parse_args()
 reels=[args.reel] if args.reel else ['collapse','overhead']
 if args.all:
  run('study')
  run('parallax')
  run('textpath')
  if 'collapse' in reels:
   for script in ['crown','shards','storm','fragments']:run(script)
  if 'overhead' in reels:
   for script in ['homage','flight','depth','bed','fallen']:run(script)
 if args.all or args.mix:
  run('assembly',*reels)
 elif args.review:
  run('assembly','--review',*reels)
 else:
  run('assembly','--check',*reels)
  if not args.reel:run('assembly','--check','layers')
  return
 run('proof',*reels)
if __name__=='__main__':main()
