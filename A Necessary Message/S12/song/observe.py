"""Motion notes from stabilised crops of the common negative."""
from city import *
def stack(title,regs,times,wide):
 photos=[]
 for n,v in grab(times):
  q='B' if n<=4416 else 'C'
  m=local(q,n)
  rows=[localize(v,m,r) for r in regs]
  total=block(np.hstack(rows),n,wide)
  photos.append(total)
 dump(title,np.vstack(photos))
if __name__=='__main__':
 stack('flakes',[
  (1423,703,1826,942),(1641,903,1893,1142),(1285,106,1708,345),(2110,272,2403,511)],
 [4379,4383,4388,4390,4396,4404,4409,4415,4424,4452,4476,4505,4515],947)
 stack('gale',[
  (267,537,752,832),(1374,621,1871,916),(1664,942,2000,1237)],
 [4424,4430,4438,4447,4465,4475,4481,4486,4492,4498,4504,4512,4517],933)
