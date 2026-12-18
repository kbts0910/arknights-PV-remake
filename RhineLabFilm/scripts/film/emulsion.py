"""Unexposed emulsion, dust and a specimen growth envelope. No media input."""
from timeline import ROOT
import cv2
import numpy as np
dest=ROOT/'assets/film/surfaces'
def save(name,d):
 cv2.imwrite(str(dest/f'{name}.png'),np.clip(d,0,255).astype(np.uint8))
def field(w,h,rng):
 def fb(*pairs):
  a=np.zeros((h,w),np.float32)
  for scale,weight in pairs:
   a+=cv2.resize(rng.standard_normal((max(2,round(h/scale)),max(2,round(w/scale))),dtype=np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*weight
  return a
 return fb
def glass():
 w,h=2200,1050
 rng=np.random.default_rng(9643)
 y,x=np.mgrid[:h,:w].astype(np.float32)
 fb=field(w,h,rng)
 scuffs=np.zeros_like(y)
 for j in range(4):
  stain=fb((120-j*21,.65),(43,.52),(22,.28),(9,.2),(4,.13),(2,.1),(1,.05))
  scuffs+=np.maximum(.29-np.abs(stain-1.85),0)*np.maximum(fb((30,.67),(14,.33),(7,.22),(3,.77),(1,.39))-.13,0)*290
 m=np.zeros_like(scuffs)
 for i in range(122):
  u,v=rng.uniform([50,-90],[w,h]);a=rng.choice([-.3,.2,.6,-1.77])+rng.random()*.2
  length=5+rng.pareto(2)*47
  for j in range(1+rng.geometric(.44)):
   p=tuple(int(x) for x in (u,v))
   u+=np.cos(a)*length;v+=np.sin(a)*length
   a+=rng.normal(0,.21)
   cv2.line(m,p,(int(u),int(v)),float(rng.pareto(2)*36+8),1,cv2.LINE_AA)
 dust=np.maximum(fb((38,.2),(6,.28),(2,.28),(1,.43))-1.74,0)*380
 for u,v in [(1538,409),(1731,877),(1823,595),(1450,898),(1366,108)]:
  dust+=np.maximum(fb((32,.28),(7,.3),(3,.41),(1,.44))-.75,0)*np.exp(-((x-u)**2/168+y*0+(y-v)**2)/3400-((x-u)**2)/9600)*160
 tex=(scuffs+dust+m*rng.random((h,w)))*np.clip((x-1150)/280,.15,1)
 save('dust',cv2.GaussianBlur(tex,(3,3),.44))
def envelope():
 w=h=966
 y,x=np.mgrid[:h,:w].astype(np.float32);x+=450;y+=52
 rng=np.random.default_rng(963)
 fb=field(w,h,rng)
 def oval(x0,y0,sx,sy,lean=0):
  return np.sqrt(((x-x0+lean*(y-y0))/sx)**2+((y-y0)/sy)**2)
 # A growth-free crescent in the upper left. Outer section becomes
 # increasingly opaque around two smaller lacunae.
 gap=np.minimum.reduce([oval(641,217,100,137,.29),oval(676,300,80,78,-.23),oval(734,213,52,103,.18)])
 gap+=fb((54,.087),(20,.049),(12,.045),(6,.026))
 gradient=(x-490)*.00034+(535-y)*.00015+fb((175,.15),(67,.055))
 nucleus=oval(905,519,239,272,.68)
 a=1.-np.clip((gap-.74)*.78,0,1)
 b=.64+gradient-np.maximum(1.-nucleus,0)*.37
 c=.46+gradient*.33+fb((161,.079),(71,.065),(36,.022))-.36*ovalmask(oval(1050,525,129,154))-.16*ovalmask(oval(625,243,131,224))
 save('medium',np.dstack((c,b,a))*255)
def ovalmask(v):return np.exp(-v**2)
if __name__=='__main__':
 dest.mkdir(exist_ok=True,parents=True)
 glass();envelope()
