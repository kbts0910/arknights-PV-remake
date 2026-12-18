"""Identify flakes and inconsistent specular highlights for retiming."""
from validate import *
def study(n):
 q=load('calc'+str(n)+'.png')
 v=load('check'+str(n)+'.png')
 blue=U(gray(v))-gray(q)
 pos=U(blue>60.)
 neg=U(blue<-60.)
 for k,m in enumerate((pos,neg)):
  bw=np.uint8(m)
  bw=cv.morphologyEx(bw,cv.MORPH_OPEN,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))
  bw=cv.morphologyEx(bw,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
  count,index,stats,centers=cv.connectedComponentsWithStats(bw,8)
  ranks=np.argsort(-stats[1:,4])+1
  items=[]
  for i in ranks[:6]:
   x,y,w,h,size=stats[i]
   if size<40:break
   # Sample native colour of each compact feature.
   tags=(index[y:y+h,x:x+w]==i)
   actual=v[y:y+h,x:x+w][tags]
   est=q[y:y+h,x:x+w][tags]
   items.append('%d,%d %dx%d, %d -> %d'%(centers[i,0],centers[i,1],w,h,np.mean(est),np.mean(actual)))
  print(n,'absent' if k==0 else 'too bright',' | '.join(items),flush=True)
if __name__=='__main__':
 for n in [4328,4353,4375,4377,4378,4394,4417,4427,4438,4450,4467,4470,4492,4502,4503,4516,4518,4520]:study(n)
