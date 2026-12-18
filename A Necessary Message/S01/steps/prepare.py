from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'.tools'))
import cv2 as cv, numpy as np

# Pose and source region. The paper plane, ink and powder wake are animated separately.
keys={
 'swing':(402,661,1310),'lift':(365,955,1660),
 'angle':(371,887,1510),'press':(374,685,1460),
 'toe':(377,430,1090),'heel':(381,120,709),
 'stride':(384,643,1300),'suspended':(387,830,1580),
 'land':(393,619,1310),'plant':(396,395,1190),
 'sole':(399,177,981)
}

def mask(x):return np.clip(x,0,1)

def paint(img,name,left,right):
 crop=img[:,left:right].copy()
 h,w=crop.shape[:2]
 y,x=np.mgrid[0:h,0:w]
 edge=mask(np.minimum(x,w-x)/84)
 lum=cv.cvtColor(crop,cv.COLOR_BGR2GRAY).astype(np.float32)
 ink=mask((222-lum)/40)
 ink=np.maximum(ink,cv.GaussianBlur(ink,(0,0),11)*.78)
 if name=='heel':
  edge*=mask((np.interp(y,[0,75,181,270,358,400],[673,618,535,538,580,580])-left-x+11)/14)
 alpha=np.round(255*edge*ink).astype(np.uint8)
 col=(crop.astype(np.float32)-[225,223,222])/np.maximum(.22,ink[...,None])+[225,223,222]
 cv.imwrite(str(root/(name+'.png')),np.dstack([np.clip(col,0,255).astype('uint8'),alpha]))
 
def build():
 reader=cv.VideoCapture(str(root.parents[1]/'A Necessary Message.mp4'))
 reader.set(cv.CAP_PROP_POS_FRAMES,350)
 for n in range(350,403):
  ok,img=reader.read()
  if not ok:raise RuntimeError(n)
  img=img[256:816]
  for name,(key,left,right) in keys.items():
   if key==n:paint(img,name,left,right)
  if n==377:
   cv.imwrite(str(root/'paper.png'),img[:,1205:1870])
  if n==368:
   crop=img[:350,560:1020].copy()
   y,x=np.mgrid[0:350,0:460]
   a=mask(np.minimum(np.minimum(x,460-x),np.minimum(y,350-y))/60)
   alpha=np.round(255*a*mask((222.-crop[:,:,1])/37)).astype('uint8')
   cv.imwrite(str(root/'wake.png'),np.dstack([crop,alpha]))
 reader.release()

if __name__=='__main__': build()
