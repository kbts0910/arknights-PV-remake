"""Measure the screen lettering in its own coordinates."""
from lens import *
from printprobe import white
DETAIL={
'Hilt':[
 ('Rage',(244,293,480,860),(381,255)),
 ('Blade',(591,469,1087,599),(342,144)),
 ('Battles',(1110,508,1338,578),(226,168)),
 ('End',(1651,507,1772,575),(257,166)),
 ('Meta',(120,632,231,923),(158,206))],
'Silk':[
 ('Peace',(240,157,460,858),(200,152)),
 ('Rage',(1754,188,1919,862),(176,176)),
 ('Life',(65,348,235,774),(175,153)),
 ('Line',(695,505,1218,562),(238,131)),
 ('Scratch',(1426,136,1700,590),(140,110))],
'Sight':[
 ('Crown',(197,190,1543,648),(114,136)),
 ('Tips',(169,293,548,666),(115,136)),
 ('Line',(659,517,907,561),(67,155)),
 ('Blade',(934,481,992,878),(89,163))],
'Song':[
 ('Tomorrow',(132,137,1797,318),(89,209)),
 ('East',(1278,145,1880,288),(143,219)),
 ('West',(90,148,654,307),(126,209)),
 ('Song',(545,709,1387,938),(126,209)),
 ('Line',(675,338,936,386),(120,159)),
 ('FrameLeft',(171,245,558,440),(118,162)),
 ('FrameRight',(1375,306,1672,413),(122,132))]}
def navy(v):
 b,g,r=[U(v[:,:,i]) for i in range(3)]
 return u8(255*fade(abs(b-31.)+abs(g-26.)+abs(r-24.),35.,8.))
def monochrome(v,k):
 return [white(v),navy(v)] if k=='Song' else [white(v)]
def match(p,q,rect,margins):
 l,t,r,b=rect;dx,dy=margins
 med=(l-dx,t-dy,r+dx,b+dy)
 x0,y0,x1,y1=med
 a=p[t:b,l:r]
 b=warp(q,move(-x0,-y0),(x1-x0,y1-y0))
 ratio=.375 if a.size>300000 else .5
 m=max(7,round(a.shape[1]*ratio));n=max(7,round(a.shape[0]*ratio))
 w=m+2*round(dx*ratio);h=n+2*round(dy*ratio)
 g=cv.matchTemplate(area(b,(w,h)),area(a,(m,n)),cv.TM_CCOEFF_NORMED)
 _,_,_,(x,y)=cv.minMaxLoc(g)
 u=max(0,int(round(x/ratio))-6);v=max(0,int(round(y/ratio))-6)
 a0=b[v:v+a.shape[0]+12,u:u+a.shape[1]+12]
 z=cv.matchTemplate(a0,a,cv.TM_CCOEFF_NORMED)
 _,s,_,(i,j)=cv.minMaxLoc(z)
 def parabola(a,b,c):return .5*(a-c)/min(-.00001,a+c-2*b)
 ti=parabola(*z[j,i-1:i+2]) if 0<i<z.shape[1]-1 else 0.
 tj=parabola(*z[j-1:j+2,i]) if 0<j<z.shape[0]-1 else 0.
 return u+i+ti-dx,v+j+tj-dy,s
def run(k):
 p=monochrome(frame(ref(k)),k)
 keys=DETAIL[k]; rows=[]
 for n,v in grab(interval(k)):
  q=monochrome(v,k);data=[n]
  for label,rect,margins in keys:
   idx=int(label.startswith('Frame'))
   data.extend(match(p[idx],q[idx],rect,margins))
  rows.append(data)
  if n%12==0 or n==interval(k).start:print(n,*np.round(data[1:10],2),flush=True)
 cols=['n']+[q+'_'+c for q,_,_ in keys for c in ['x','y','q']]
 np.savetxt(str(QA/('print_'+k+'.csv')),rows,delimiter=',',fmt='%.6f',header=','.join(cols))
if __name__=='__main__':run(sys.argv[1])
