"""Probe the pen's movement and the final moving caption."""
from stage import *
SAMPLE=(1342,289,1438,367)
def noise(n,v):
 x0,y0,x1,y1=SCOPE
 t=U(v[box(SCOPE)])
 b,g,r=cv.split(t)
 if n<3591:
  a=fade(r-b,33.,104.)*fade(g-b,20.,48.)*fade(r,156.,211.)
  return a
 g=gray(t)
 return (g-blur(g,4.))
def positions(v,n):
 q=v[526:555,1180:1830]
 b,g,r=cv.split(U(q))
 y=np.arange(526,555)[:,None]
 if n<3591:printed=fade(r-g,16.,53.)*fade(g-b,11.,45.)
 else:
  t=gray(q)
  if n<3640:printed=fade(t,184.,124.)
  else:printed=fade(t,t.mean()*.83,t.mean()*.66)
 energy=np.sum(printed[6:22],axis=0)
 ind=np.flatnonzero(energy>2.75)
 if not len(ind):return ''
 items=[(int(s[0])+1180,int(s[-1])+1180) for s in np.split(ind,np.where(np.diff(ind)>6)[0]+1)]
 return ' '.join(str(a)+'-'+str(b) for a,b in items if b-a>3)
def run():
 ref=noise(3618,frame(3618))
 rect=(1336-1190,289-132,1403-1190,354-132)
 x,t,r,b=rect
 seed=ref[t:b,x:r]
 rows=[]
 for n,v in grab(samples(range(3588,3661))):
  o=noise(n,v)
  dm=cv.matchTemplate(o[t-16:b+16,x-16:r+16],seed,cv.TM_CCOEFF_NORMED)
  _,score,_,(i,j)=cv.minMaxLoc(dm)
  dx=i-16;dy=j-16
  if i>0 and i<32:dx+=float((dm[j,i+1]-dm[j,i-1])/(4*score-2*dm[j,i-1]-2*dm[j,i+1]+.0001))
  if j>0 and j<32:dy+=float((dm[j+1,i]-dm[j-1,i])/(4*score-2*dm[j-1,i]-2*dm[j+1,i]+.0001))
  rows.append([n,score,dx,dy])
  if n<3606 or n%3==0:
   a=U(v[290:333,1339:1394]).reshape(-1,3)
   probe=np.percentile(a,[98,99],axis=0)[0].astype(int)
   print(n,round(score,3),round(dx,2),round(dy,2),probe,positions(v,n),flush=True)
 np.savetxt(str(QA/'pressure.csv'),rows,fmt='%.7f',delimiter=',')
if __name__=='__main__':run()
