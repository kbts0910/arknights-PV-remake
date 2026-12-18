from composite import *
from stride import path
def grid():
 v=c.VideoCapture(str(D.parent/'A Necessary Message.mp4'))
 ns=[94,125,146,168,199,215,237,242,246,250,254,258,262,266,270,274,278,282,286,290,294,298,302,306,310,314,318,322,326,330,334,338,342,348,351,354]
 rows=[]
 for n in range(max(ns)+1):
  v.grab()
  if n not in ns:continue
  im=v.retrieve()[1][256:816]
  b=n>=222
  x,y=path(n,b).astype(int)
  w,h=(92,98) if b else (64,70)
  y+=42 if b else 24
  x-=17
  both=np.hstack([c.resize(p[y-h:y+h,x-w:x+w],(170,182)) for p in [im,paint(n)]])
  c.putText(both,str(n),(5,170),0,.5,(0,0,170),1,c.LINE_AA)
  rows.append(both)
 c.imwrite('stride/contact.jpg',np.vstack([np.hstack(rows[k:k+4]) for k in range(0,len(rows),4)]),[c.IMWRITE_JPEG_QUALITY,89])
grid()