from pathlib import Path
import numpy as np,sys,json
D=Path(__file__).resolve().parent
S=D.parent
sys.path.insert(0,str(S.parent/'.tools'))
import cv2 as cv
cv.setNumThreads(2)
def path(n,b):
 d=n-(230 if b else 80)
 return np.array([1034.8+1.675*d,202.8-.538*d] if b else [1862.-3.052*d+.00342*d*d,96.7+.468*d])
def s(n,b):return 1.+.00032*(n-284) if b else 1.04-.00131*(n-80)
def sample():
 v=cv.VideoCapture(str(S.parent/'A Necessary Message.mp4'))
 v.set(cv.CAP_PROP_POS_FRAMES,56)
 shots={}
 for n in range(56,326):
  im=v.read()[1][256:816]
  if n<79:continue
  b=n>=222
  x,y=path(n,b);mag=s(n,b)
  mat=np.array([[mag,0,x-105*mag],[0,mag,y-60*mag]])
  crop=cv.warpAffine(im,mat,(196,196),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)
  g=cv.cvtColor(crop,cv.COLOR_BGR2GRAY)
  if n<100:g=np.clip(g*43./(n-57),0,255).astype('uint8')
  shots[n]=g
 v.release();np.savez_compressed(D/'analysis.npz',n=np.array(list(shots)),g=np.stack(list(shots.values())))
 return shots
def read():
 z=np.load(D/'analysis.npz');return dict(zip(z['n'],z['g']))
def breaks(raw):
 for n,g in raw.items():
  if n==79:continue
  x0,x1,y0,y1=(48,137,45,145) if n>=222 else (61,122,43,103)
  q=cv.matchTemplate(raw[n-1][y0-8:y1+8,x0-8:x1+8],g[y0:y1,x0:x1],cv.TM_CCOEFF_NORMED)
  if q.max()<.94: print(n,int(100*q.max()),end=' ')
if __name__=='__main__':breaks(sample())

