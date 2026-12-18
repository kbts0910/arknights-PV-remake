"""Optional remeasurement of three supplied, static brand marks.

Only simplified closed outlines are retained. No raster image is produced.
The resulting drawing coordinates are versioned, so the scene builder
doesn't require the reference video.
"""
from timeline import ROOT
import cv2,json,numpy as np
v=cv2.VideoCapture(str(ROOT/'reference/source.mp4'))
data={}
for n,f,box,threshold in [
 ('bili',33,(720,494,284,135),71),('gryph',110,(840,485,242,125),108),('ark',7900,(832,473,261,113),111)]:
 v.set(1,f);ok,im=v.read();assert ok
 x,y,w,h=box
 src=cv2.cvtColor(im[y:y+h,x:x+w],cv2.COLOR_BGR2GRAY)
 # Supersample edges before simplifying and snap to quarter-pixel units.
 a=cv2.resize(src,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
 if n=='gryph':a[372:,358:]=0
 paths=cv2.findContours((a>threshold).astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0]
 data[n]=[]
 for path in paths:
  if cv2.contourArea(path)<18:continue
  pts=(cv2.approxPolyDP(path,2.,True).reshape(-1,2)/4+.125).round(2)
  if len(pts)>2:data[n].append(pts.tolist())
v.release()
(ROOT/'assets/film/sigils.json').write_text(json.dumps(data,separators=(',',':')),'utf8')
