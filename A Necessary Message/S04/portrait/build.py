"""Rebuild the portrait, validate its 150 exposures and write local comparison sheets."""
import argparse,os,sys,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[1]
STEPS=['measure','clean','forms','pigments','body','motion','front','twig','caption',
       'headline','typeset','vector','inscription','shine','check','audit']
def run(step,*args):
 env=dict(os.environ)
 env['PYTHONPATH']=str(PROJECT/'.tools')+os.pathsep+env.get('PYTHONPATH','')
 env['PYTHONUTF8']='1'
 env['OPENBLAS_NUM_THREADS']='1'
 t=time.perf_counter()
 print('===',step,*args,flush=True)
 subprocess.run([sys.executable,'-u',str(ROOT/(step+'.py')),*args],cwd=PROJECT,env=env,check=True)
 print('completed',step,round(time.perf_counter()-t,1),'seconds',flush=True)
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--resume',choices=STEPS,default='measure',help='Reuse results strictly before the selected step')
 parser.add_argument('--check',action='store_true',help='Write side-by-side full-view contact sheets')
 parser.add_argument('--full',action='store_true',help='Measure every reconstruction against its reference')
 args=parser.parse_args()
 for step in STEPS[STEPS.index(args.resume):]:
  extra=[]
  if step=='check' and args.check:extra=['--check']
  if step=='audit' and args.full:extra=['--full']
  run(step,*extra)
if __name__=='__main__':main()
