"""Match the defocus transition with clean shape registration. Fine score on the face."""
from lens import *
def probe(back,n,img):
 q=project(back,n,cv.INTER_LANCZOS4)
 patch=q[234:789,747:1151,1]
 target=img[252:771,765:1133,1]
 levels=[0.,.35,.5,.7,.86,1.,1.25,1.5,1.8,2.25,2.75,3.5,4.5,5.76,7.,9.,11.,13.,15.,17.,19.]
 if n>=1336:levels=levels[:10]
 if n>=1331:levels=levels[:15]
 if n==1327:levels=levels[8:]
 best=None
 for sd in levels:
  rest=blur(patch,sd)
  score=cv.matchTemplate(rest,target,cv.TM_CCOEFF_NORMED)
  _,v,_,(x,y)=cv.minMaxLoc(score)
  if best is None or best[0]<v:
   best=v,sd,18-x,18-y
 return best
def main():
 z=load('study.png')
 for n,v in grab(list(range(1327,1341))+[1355,1370,1412,1438,1474]):
  print(n,*probe(z,n,v),flush=True)
def grid(study):
 def frame(l,t,r,b,i,st=50):
  u=study[region(l,t,r,b)].copy()
  line=(78,126,61)
  for m in range(st,(r-l),st):cv.line(u,(m,0),(m,b-t-1),line,1)
  for m in range(st,(b-t),st):cv.line(u,(0,m),(r-l-1,m),line,1)
  raw=study[region(l,t,r,b)]
  u=cv.addWeighted(raw,.76,u,.24,0)
  for m in range(0,r-l,st):
   for h in (18,b-t-7):cv.putText(u,str(l+m),(m,h),0,.36,(20,104,219),1,cv.LINE_AA)
  for m in range(0,b-t,st):
   for x in (4,r-l-38):cv.putText(u,str(t+m),(x,m+4),0,.36,(20,104,219),1,cv.LINE_AA)
  dump(i,u)
 frame(0,100,2000,1050,'grid',100)
 frame(250,100,1050,1050,'gleft')
 frame(900,100,1600,1050,'gright')
 frame(650,150,1250,750,'gface')
 frame(800,650,1200,1050,'ghand',25)
 frame(1200,400,2000,1050,'gribbon')
if __name__=='__main__':
 grid(load('study.png'));main()
