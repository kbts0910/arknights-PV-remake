"""Local optional measurement pass, retaining a closed silhouette and scalar paths.
The redraw uses the subject outline without interior pixels, tone, type or UI.
"""
from timeline import ROOT
import cv2,numpy as np,json
A=ROOT/'assets/film'
def get(f):
 v=cv2.VideoCapture(str(ROOT/'reference/source.mp4'));v.set(1,f);ok,a=v.read()
 assert ok;v.release();return a
def silhouette():
 im=get(1840);roi=im[:,491:1501,1]
 shape=np.uint8(roi<132)
 # Replace the entire subtitle band by interpolation of the *outside*
 # contours of the coat on its two sides. No text geometry is traced.
 def signed(m):
  return cv2.distanceTransform(m,cv2.DIST_L2,3)-cv2.distanceTransform(1-m,cv2.DIST_L2,3)
 a=signed(shape[1013:1014]).ravel();b=signed(shape[1056:1057]).ravel()
 for j in range(1014,1056):
  q=(j-1013)/43;shape[j]=(a*(1-q)+b*q)>0
 cs,_=cv2.findContours(shape,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
 paths=[]
 for c in cs:
  if cv2.contourArea(c)<9:continue
  pts=cv2.approxPolyDP(c,1.03,True).reshape(-1,2)+[491-1000,-540]
  if len(pts)>2:paths.append(pts.tolist())
 print(len(paths),'curves',sum(map(len,paths)),'anchors')
 (A/'kristen.json').write_text(json.dumps(paths,separators=(',',':')))
def signals():
 # Compute centre of the moving green readout, not a matte or pixels.
 v=cv2.VideoCapture(str(ROOT/'reference/source.mp4'));v.set(1,1818)
 hits=[]
 for f in range(1818,5199):
  ok,im=v.read();assert ok
  b,g,r=cv2.split(im[:,420:440].astype('float32'))
  y,x=np.where((g-b>93)&(g-r>14))
  if len(y)>28:hits.append([f,int(round(np.mean(y)))])
 v.release()
 pts=[]
 for a,z in [(1818,2358),(2360,5196)]:
  rows=np.float32([p for p in hits if a<=p[0]<=z])
  pts.extend(np.int32(cv2.approxPolyDP(rows,1.18,False)).reshape(-1,2).tolist())
 (A/'locator.json').write_text(json.dumps(pts,separators=(',',':')))
if __name__=='__main__':silhouette();signals()
