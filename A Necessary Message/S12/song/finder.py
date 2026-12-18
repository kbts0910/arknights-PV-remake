from validate import *
from rig import *
from dust import *
def draw():
 rows=[]
 for n in (4378,4394,4427,4438,4450,4467,4492,4502,4516,4518):
  v=load('check'+str(n)+'.png')
  q=load('calc'+str(n)+'.png')
  dx,dy=gust(n)
  x,y=np.rint(transform([1650+dx,888+dy],local('C' if n>4416 else 'B',n))).astype(int)
  tile=np.hstack([a[y-171:y+171,x-148:x+171] for a in [v,q]])
  cv.putText(tile,str(n),(5,19),0,.56,(93,176,235),1,cv.LINE_AA)
  rows.append(tile)
 for j in range(0,10,4):dump('cinders'+str(j),np.vstack(rows[j:j+4]))
if __name__=='__main__':draw()
