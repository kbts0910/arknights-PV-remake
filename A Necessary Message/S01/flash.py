"""Roll the flash through both cuts using local, staggered opacity curves.
The old and new figures are never fully visible in the same exposure."""
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from Studio.layers import state
N=[217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,235]
UP=[0,0,.04,.081,.09,.105,.105,.10,.08,.066,.155,.12,.082,.069,.065,.045,.024,.01,0]
START=[0]*7+[.31,.315,.32,.734,.755,.806,.845,1,1,1,1,1]
HERO=[0]*7+[.26,.28,.31,.86,.88,.89,.90,1.,1.,1.,1.,1.]
OUT=[1.,1.,1.,1.,.67,.62,.62,.29,.24,.22,0.,0.,0.,0.,0.,0.,0.,0.,0.]
RIB=[0]*7+[.085,.12,.13,.24,.28,.325,.35,.59,.62,.67,.88,1.]
def grade(name,n,a):
 i=n-217
 if name=='Flash':return UP[i]
 if name.startswith(('A04_','A03_','A02_')):return a*OUT[i]
 if name.startswith('A05_'):return a
 if name.startswith('B'):
  x=min(1.,(n-222.)/9.)
  if x<.001:return a
  base=min(a/x,1.)
  if name.startswith('B03'):return base*RIB[i]
  if name.startswith('B04'):return base*HERO[i]
  if name.startswith('B01_Paper'):return (0.10 if n<227 else 1.)
  if name.startswith('B05') or name.startswith('B06'):return base*min(1,START[i]+.07)
  return base*START[i]
 return a
def exposure(obs):
 out=[]
 for ob in obs:
  name=ob['name'];ks=ob['keys']
  lo=max(217,ks[0][0]);hi=min(235,ks[-1][0])
  if lo>hi or not name.startswith(('Flash','A02_','A03_','A04_','A05_','B0')):
   out.append(ob);continue
  new=[k for k in ks if k[0]<lo]
  for n in range(lo,hi+1):
   k=[n,*state(ks,n)]
   k[4]=float(grade(name,n,k[4]))
   new.append(k)
  out.append(dict(ob,keys=new+[k for k in ks if k[0]>hi]))
 return out
def light_layers():
 import json
 for o in json.loads((D/'frost/light.json').read_text())['layers']:
  o['file']=o['file'].replace('S01/','')
  for k in o['keys']:k[2]+=256
  yield o
def prove():
 from Studio.source import grab,save,fit,c
 import sys
 sys.path.insert(0,str(D))
 import composite as p
 p.layers=sorted(exposure(p.scene['layers'])+list(light_layers()),key=lambda o:o['z'])
 v=c.VideoCapture(str(D/'v8/Snowfield_01.mp4'));v.set(1,217)
 rows=[]
 for n,q in grab(range(217,236)):
  a=v.read()[1][256:816]
  b=p.paint(n)
  z=c.absdiff(q,b)
  print(n,*np.round([c.absdiff(q,a).mean(),z.mean(),*[np.mean(u[:,:,1].astype('float32')-q[:,:,1]) for u in (a,b)],z[78:323,862:1180].mean(),z[:272,1340:1710].mean()],2),flush=True)
  if n in (218,220,221,222,224,226,227,228,229,230,231,233):
   row=fit(np.hstack([q,a,b]),.235);c.putText(row,str(n),(3,22),0,.52,(49,55,164),1,c.LINE_AA)
   rows.append(row)
   if len(rows)==6:
    save(D/'glaze/study'/f'switch_{n}.jpg',np.vstack(rows));rows=[]
 v.release()
if __name__=='__main__':prove()
