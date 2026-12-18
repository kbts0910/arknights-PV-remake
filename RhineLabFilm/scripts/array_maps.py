"""Local gradients for the backlit card instances, in linear spatial coordinates."""
import numpy as np,cv2,os
from pathlib import Path
from PIL import Image
os.chdir(Path(__file__).resolve().parents[1])
def rgb(v):return np.array(list(bytes.fromhex(v)))
def blend(a,z,t):return a+(z-a)*np.clip(t,0,1)[...,None]
def save(name,a):
 Image.fromarray(np.uint8(np.clip(a,0,255))).save('assets/'+name+'.png')
def bell(x,c,w):return np.exp(-.5*((x-c)/w)**2)
pin=np.array(Image.open('assets/pin.png')).astype(float)
for k in range(2):
 y,x=np.ogrid[0:1:740j,0:1:1000j]
 # Printed face. Very little of it is visible between consecutive neighbours.
 a=blend(rgb('ebd7c6' if k==0 else 'c8b4a2'),rgb('86664e' if k==0 else '826444'),1-np.exp(-8*y))+np.zeros((1,1000,1))
 a+=((bell(x,.036,.022)*11+bell(x,.01,.044)*27+bell(y,.002,.004)*10+bell(y,.036,.0015)*5-bell(y,.041,.0018)*6+bell(x,.994,.008)*19)[:,:,None])
 # Recessed lips and a thin reflection from the neighbour below the loaded tab.
 a+=((bell(x,.018,.0025)*9-bell(x,.022,.002)*6+bell(x,.051,.002)*6+
     bell(y,.055,.006)*5+bell(y,.10,.021)*10+bell(y,.21,.086)*7)[:,:,None])
 a+=bell(x,.86,.35)[:,:,None]*bell(y,.10,.125)[:,:,None]*15
 a[(x>.045)&(x<.092)&(y<.061)]=rgb('dfc9b8')
 a[(x>.046)&(x<.091)&(y<.057)]=rgb('e9dcd0')
 a[(x>.048)&(x<.090)&(y<.056)]=rgb('dfcfc0')
 for px,py in [(978,32),(30,707)]:
  s=16;yy,xx=np.ogrid[-s:s,-s:s];mask=np.hypot(yy,xx)<s
  spot=cv2.resize(pin,(2*s,2*s))
  a[py-s:py+s,px-s:px+s][mask]=spot[mask]*[1.1,.975,.815]-[15,15,15]
 save('face'+str(k),a)
 y,x=np.ogrid[0:1:144j,0:1:1000j]
 a=blend(rgb('eedcd1' if k==0 else 'baa38b'),rgb('d6beac' if k==0 else 'aa9074'),y**.65)+np.zeros((1,1000,1))
 a+=((bell(y,.94,.04)*5+bell(y,.13,.017)*9-bell(y,.79,.04)*3+bell(x,.02,.05)*12+bell(x,.985,.03)*12)[:,:,None])
 a+=((bell(x,.028,.027)*11-bell(x,.965,.017)*9+bell(y,.58,.014)*5+bell(y,.48,.145)*8)[:,:,None])
 a[(x>.045)&(x<.092)&(y>.45)]=rgb('fff3eb')
 save('top'+str(k),a)
 y,x=np.ogrid[0:1:740j,0:1:108j]
 a=blend(rgb('dac2af' if k==0 else 'c0a792'),rgb('fffbf9' if not k else 'fef0e8'),bell(y,.43,.20)*1.12)+np.zeros((1,108,1))
 a+=((bell(x,.13,.12)*12+bell(x,.96,.035)*9-bell(x,.66,.1)*5-bell(y,.82,.16)*47)[:,:,None])
 a+=((bell(x,.43,.015)*5-bell(x,.48,.014)*9+bell(x,.62,.016)*6+bell(x,.8,.09)*8)[:,:,None])
 save('edge'+str(k),a)
