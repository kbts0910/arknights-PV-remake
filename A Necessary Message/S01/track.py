from scan import *
from scipy.ndimage import median_filter
frames={}
nums=[*range(55,366,3),100,105,142,150,175,210,235,242,255,286,310,342,345,350]
for i,im in readframes(55,366):
 if i in nums:frames[i]=c.cvtColor(im,c.COLOR_BGR2GRAY)
def track(ref,x,y,w,h,i,ex,ey,winx,winy):
 template=frames[ref][y:y+h,x:x+w]
 x0,y0=max(0,int(ex-winx)),max(0,int(ey-winy))
 f=frames[i][y0:int(ey+h+winy),x0:int(ex+w+winx)]
 if min(f.shape[0]-h,f.shape[1]-w)<0:return (0,0,0)
 _,mx,_,(xx,yy)=c.minMaxLoc(c.matchTemplate(f,template,c.TM_CCOEFF_NORMED))
 return (x0+xx-x,y0+yy-y,round(mx,2))
for i in sorted(frames):
 if i%9!=1:continue
 if i<224:
  print(i,*[track(142,x,y,w,h,i,x+(142-i)*2,y,180,65) for x,y,w,h in [(352,58,185,148),(830,365,150,132),(1440,130,89,96),(1730,42,76,173)]])
 else:
  print(i,*[track(342,x,y,w,h,i,x+(342-i)*k,y,100,65) for x,y,w,h,k in [(429,58,97,225,0),(1510,36,132,263,1.7),(1660,105,148,216,1.7),(1060,430,205,117,1.3)]])
