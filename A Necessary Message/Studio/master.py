"""Build complete movements or join the local edit with one audio clock.
Windows cmd, from A Necessary Message, after setting PYTHONPATH=.tools:
    python -m Studio.master section 2
    python -m Studio.master join
    python -m Studio.master review
    python -m Studio.master audit
"""
from .encode import *
import argparse
CUTSHEET=[500,605,746,845,1097,1222,1327,1477,1716,1898,2147,2316,2416,2482,2683,2869,3062,3283,3400,3549,3668,3912,4118,4328,4521,4714,4811,4895,5114,5297,5375,5625,5821]
def chapter(k):
 a,b=FRAMES[k-1:k+1]
 if k==1:
  cfg=dict(os.environ)
  cfg['PYTHONPATH']=str(ROOT/'.tools')
  for args in (['extend.py'],['composite.py','render'],['demo.py']):
   sp.run([sys.executable,*args],cwd=ROOT/'S01',env=cfg,check=True)
  verify(ROOT/'S01/Snowfield_01.mp4',500)
  return
 ticks=[n for n in CUTSHEET if a<=n<=b]
 assert ticks[0]==a and ticks[-1]==b
 for i,j in zip(ticks,ticks[1:]):cut(i,j)
 assemble(ticks)
def join():
 parts=[(ROOT/'S01/Snowfield_01.mp4',0,500)]+[(part(i,j),i,j) for i,j in zip(CUTSHEET,CUTSHEET[1:])]
 addaudio(parts,WATCH/'Remake.mp4')
def review():
 compare(WATCH/'Remake.mp4',WATCH/'Full_Comparison.mp4',0,FRAMES[-1],'09')
def audit():
 for f,sz in [('Remake.mp4',(1920,1080)),('Full_Comparison.mp4',(1920,2304))]:
  data=verify(WATCH/f,FRAMES[-1],shape=sz,deep=True)
  assert data.get('audio_codec')=='aac'
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('action',choices=('section','join','review','audit','all'))
 p.add_argument('movement',nargs='?',type=int,choices=range(1,16))
 a=p.parse_args()
 if a.action=='section':
  if a.movement is None:p.error('section needs a number from 1 to 15')
  chapter(a.movement)
 elif a.action=='all':
  for k in range(1,16):chapter(k)
  join();review();audit()
 else:globals()[a.action]()
