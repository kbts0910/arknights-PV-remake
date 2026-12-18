"""Trace individual counters and the different horizontal timing of the two ribbons of text."""
from headline import *
GLYPHS={
 'One':[(95,338),(339,454),(455,663)],
 'Blade':[(1208,1338),(1340,1438),(1440,1566),(1566,1698),(1701,1897)],
 'The':[(93,221),(221,356),(356,562)],
 'Earth':[(1201,1417),(1418,1508),(1511,1637),(1638,1745),(1749,1882)]}
CLEAR={'One':(1342,1405),'Blade':(1362,1406),'The':(1432,1476),'Earth':(1436,1476)}
@lru_cache(4)
def masks(k):return np.load(str(QA/(k+'.npz')))['a']
def horiz(left,right,xa,xb,margin=116):
 p=U(right[:,xa:xb])/255.
 q=U(left)/255.
 a=max(0,xa-margin);b=min(left.shape[1],xb+margin)
 z=cv.matchTemplate(blur(q[:,a:b],1.5),blur(p,1.5),cv.TM_CCOEFF_NORMED)
 _,v,_,(x,_)=cv.minMaxLoc(z)
 f=0.
 if x>0 and x<z.shape[1]-1:
  j,k,m=z[0,x-1:x+2];f=(j-m)*.5/min(j+m-2*k,-.00002)
 return a+x+f-xa,v
def offsets():
 data=[]
 for k,(n,m,l,r,a) in WORDS.items():
  plate=masks(k)
  mid=plate[a-n]
  for t in range(CLEAR[k][0],m+1):
   for i,(x0,x1) in enumerate(GLYPHS[k]):
    u,q=horiz(plate[t-n],mid,x0-l,x1-l)
    data.append([t,list(WORDS).index(k),i,u,q])
 np.savetxt(str(QA/'tracking.csv'),data,fmt='%.6f',delimiter=',',header='frame,word,glyph,tx,score')
if __name__=='__main__':offsets()
