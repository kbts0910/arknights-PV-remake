from Studio.source import *
from pathlib import Path
import json
D=ROOT/'S01'
E=D/'frost';E.mkdir(exist_ok=True)
obs=json.loads((D/'scene.json').read_text())['layers']
def short():
 rows=[]
 for n,q in grab([61,75,87,96,125,150,179,199,218,221,224,227,231,234,237,245]):
  im=fit(q,.415)
  c.putText(im,str(n),(7,27),0,.68,(54,46,190),2,c.LINE_AA)
  rows.append(im)
  if len(rows)==4:
   save(E/f'guide_{n}.jpg',np.vstack(rows));rows=[]
 for o in obs:
  name=o['name']
  if name in ['A01_Ridge','A01_Wet_106','A05_Halo','A06_Title','Flash','Fade','A04_Collar_106','Dry_Brush_106_02','B01_Paper']:
   tex=read(D/o['file'])
   print(name,o['z'],tex.shape,tex[:,:,3].mean(),tex[:,:,:3].mean(),o['keys'][0],o['keys'][-1])
   a=np.full((*tex.shape[:2],3),222.)
   b=tex[:,:,3:]/255.
   if tex.shape[1]>=1200:save(E/f'plate_{name}.jpg',fit(u8(a*(1-b)+tex[:,:,:3]*b),.31))
if __name__=='__main__':short()
