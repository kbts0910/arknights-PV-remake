"""Rebuild the snowfield cemetery artwork and verify the F1221 handoff."""
from pathlib import Path
import argparse,sys,os,subprocess,json
D=Path(__file__).resolve().parent
R=D/'review'
ROOT=D.parent.parent
sys.path[:0]=[str(ROOT),str(ROOT/'.tools')]
sys.dont_write_bytecode=True
from Studio.layers import Scene,read,np
def audit():
 for f in D.glob('*.py'):compile(f.read_text('utf8'),f.name,'exec')
 sc=Scene([D/'layers.json'])
 assert sorted(sc.byframe)==list(range(1097,1222))
 assets={}
 for obj in sc.layers:
  file=ROOT/obj['file']
  assert file.is_relative_to(D) and file.is_file(),file
  k=np.array(obj['keys'])
  assert len(k)>0 and k.shape[1]==6 and np.isfinite(k).all() and np.all(np.diff(k[:,0])>0),obj['name']
  if file in assets:continue
  im=read(file)
  assert im is not None and im.ndim==3 and im.shape[2] in (3,4),file
  if im.shape[2]==3:print('RGB artwork',file.name,im.shape)
  assets[file]=file.stat().st_size
 ospec=Scene([D/'overlay.json'])
 assert len(ospec.byframe[1221])==8
 for o,p in ospec.byframe[1221]:
  matches=[q for b,q in sc.byframe[1221] if b['file']==o['file']]
  assert len(matches)==1 and np.allclose(matches[0],p),(o['name'],matches,p)
 print('%d frames, %d tracks, %d assets, %.3f MiB, F1221 overlay 8/8 valid'%(len(sc.byframe),len(sc.layers),len(assets),sum(assets.values())/2**20))
def run(module,*args):
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONPATH=os.pathsep.join([str(ROOT/'.tools'),str(ROOT)]))
 print(module,*args,flush=True)
 with (R/('quality.log' if module=='qa' else module+'.log')).open('w',encoding='utf8') as log:
  subprocess.run([sys.executable,'-u',str(D/(module+'.py')),*args],env=env,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--check',action='store_true',help='check assets and overlay only')
 p.add_argument('--measure',action='store_true',help='refresh motion and exposure measurements from the local reference')
 a=p.parse_args()
 if not a.check:
  R.mkdir(exist_ok=True)
  table={'landmarks':'anchors.csv','lyric_fit':'text.csv','probe':'words.csv','snow_load':'snow_centres.json'}
  for module,name in table.items():
   if a.measure or not (R/name).is_file():run(module)
  for module in 'background markers banner type_ground type_verse flourish snow near'.split():run(module)
  run('focus','--final')
  run('qa','--final')
 audit()
