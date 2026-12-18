"""Balance overlapping camera exposures and re-estimate the total
weight of the foreground without letting the second light leak through."""
from validate import *
from Studio.layers import draw,textures
def compensate(items,strength):
 for i in items:
  if i.get('light')!=4376:continue
  for row in i['keys']:
   n=row[0]
   if n not in (4377,4378):continue
   a=row[4];b=a*(n-4376)*.2
   row[4]=round((1.-strength)*a+strength*(a-b)/(1.-b),6)
def run():
 import copy
 plan=json.loads((D/'draft.json').read_text())
 strength=[0.,.5,1.]
 scenes=[]
 for q in strength:
  sig=copy.deepcopy(plan)
  compensate(sig['layers'],q)
  scenes.append(scene([sig]))
 for n,v in grab([4377,4378]):
  for s,sc in zip(strength,scenes):
   z=sc.render(n)
   e=cv.absdiff(v,z)
   t=np.mean(abs(U(z)-U(v)),axis=2)
   print('F',n,'strength',s,'avg',round(t.mean(),3),'p95',np.percentile(t,95),'center',np.mean(t[180:946,633:1221]),flush=True)
   if s==1.:put(QA/f'mix{n}.png',z)
if __name__=='__main__':run()
