"""Independent short paper holds within the 3–4 frame sky exposures."""
from pathlib import Path
import numpy as np,cv2 as c
D=Path(__file__).resolve().parent
A=D/'accents'
WET={469:471,475:477,482:484,488:490,495:496}
LEFT=1358;HEIGHT=324
def stains(n):
 for a,b in WET.items():
  if a<=n<b:
   yield f'PaperDry_{a}',30.81
   yield f'PaperWet_{a}',30.82
def paint():
 from Studio.source import grab,save,unit,u8
 keys=sorted([n for f in WET for n in [f-1,f]])
 y,x=np.indices((HEIGHT,1920-LEFT),dtype='float32')
 fall=unit(x/12.)*unit((HEIGHT-y-1.)/60.)
 # Far edge lies beyond the hair. Exclude the fringe of the loose tips.
 fall*=unit((x+52.-y*.38)/28.)
 for n,pic in grab(keys):
  g=pic[:HEIGHT,LEFT:,1].astype('float32')
  if n in WET:
   d=g-before
   rng=np.random.default_rng(n+572)
   soot=c.GaussianBlur(d,(5,5),.51)
   d=.72*d+.28*soot
   d*=1.+.044*rng.standard_normal(g.shape,dtype='float32')
   for (key,z),hue,change in zip(stains(n),[(251,251,251),(40,27,22)],[d,-d]):
    mask=unit(np.maximum(0.,change-.36)/np.maximum(11.,np.abs(hue[1]-before)))
    out=np.zeros((HEIGHT,1920-LEFT,4),'uint8')
    out[:,:,:3]=hue
    out[:,:,3]=u8(255.*np.minimum(.66,mask)*fall)
    save(A/(key+'.png'),out)
   print(n,abs(d[:260,12:482]).mean(),flush=True)
  before=g
if __name__=='__main__':paint()
