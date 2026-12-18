"""Trace the black central ornament and advance of its handle."""
from pigment import *
def motion():
 ids=list(range(4502,4521))
 v0=frame(4502)
 def vector(v):
  q=U(gray(v))
  return fade(q,171.,44.)
 base=vector(v0)
 for n,v in grab(ids):
  d=vector(v)
  rows=[]
  for rect in [(936,43,970,148),(929,694,987,774),(987,870,1083,983),(927,963,970,1038)]:
   l,t,r,b=rect
   x=34;y1=32;y2=min(145,1080-b)
   m=cv.matchTemplate(d[t-y1:b+y2,l-x:r+x],base[t:b,l:r],cv.TM_CCOEFF_NORMED)
   _,q,_,(u,j)=cv.minMaxLoc(m)
   rows.append((u-x,j-y1,round(q,2)))
  print(n,rows,flush=True)
if __name__=='__main__':motion()
