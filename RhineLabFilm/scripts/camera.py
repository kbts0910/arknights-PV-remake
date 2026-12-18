"""Interpolate the layout and solve a perspective camera from measured fiducials."""
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
import numpy as np,json,os
os.chdir(Path(__file__).resolve().parents[1])
tracks=json.load(open('assets/fiducials.json'))
def project(a,points):
 yaw,el,sc,x,y,d=a; u,v=np.deg2rad([yaw,el])
 X,Z=np.array(points).T;Z=Z-1.85
 k=d/(d+np.sin(u)*np.cos(v)*X-np.sin(v)*Z)
 return np.array([960+(x-960+sc*X*np.cos(u))*k,540+(y-540-sc*(Z*np.cos(v)+np.sin(u)*np.sin(v)*X))*k]).T
def curve(keys):
 return PchipInterpolator([k[0] for k in keys],[k[1:] for k in keys])
# horizontal angle, elevation, pixels per unit, target x/y of the near corner, distance.
entry=curve([(673,90,2,111,-1370,358,45),(676,90,7,112,-698,363,44),
 (680,87,31,112,-157,454,42),(686,87,29.5,112,205,461,40),
 (695,87,29,112,458,460,39),(705,87,29,112,552,460,36),
 (717,86,29,111,548,460,32),(723,82,29,110,410,452,33),
 (730,75,29,111,419,436,37),(735,72,30,114,373,509,40),
 (739,69,30,117,417,694,43),(743,66,29,123,521,588,48),(749,64,25,129,754,397,56),
 (756,63,22,135,802,355,63),(761,62,21,137,816,349,66),
 (766,61,20.5,139,774,351,68),(770,60.5,20,141,692,354,70),
 (775,60,19.5,143,582,357,72),(781,59.6,19,146,544,319,72),
 (789,59.3,19,147,538,290,72),(810,59.25,19,147,539,307,72),
 (816,59.22,19,147,536,320,72),(822,58.5,18.9,151.7,515,300,72),
 (827,57,18.7,159.6,484,262,72),(832,55.7,18.6,161,453,317,72),
 (836,55.1,18.6,162,440,333,72)])
out={}
for f in range(673,1025):
 if f<=836:
  yaw,el,sc,ax,ay,d=entry(f)
  guess=[yaw,el,sc,960.,540.,d]
  X,Y=project(guess,[[-2.5,3.7]])[0]
  k=d/(d-2.5*np.sin(np.deg2rad(yaw))*np.cos(np.deg2rad(el))-1.85*np.sin(np.deg2rad(el)))
  guess[3]+=(ax-X)/k;guess[4]+=(ay-Y)/k
  a=np.array(guess)
 if f>=774:
  pts=np.array(tracks[str(f)])
  def error(a):
   err=project([*a,72],[[2.39,3.54],[-2.36,.14],[-2.17,3.59]])-pts
   if f<829:return np.r_[err[0],err[2],(a[2]-sc)*2]
   return err.flatten()
  sol=least_squares(error,[55,19,159,680,550],bounds=([-4,5,100,300,200],[70,42,260,1300,860])).x
  b=np.r_[sol,72]
  a=b if f>836 else a+(b-a)*np.clip((f-774)/9,0,1)
 out[f]=a.round(5).tolist()
json.dump(out,open('assets/camera.json','w'))
