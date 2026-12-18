"""Survey illuminated edges in the coordinates of the backward camera move."""
from brush import *
RECT=(200,450,1920,1190)
def make():
 pose=attached('B')
 l,t,r,b=RECT
 nums=samples(range(3350,3400))
 for n,img in grab(nums):
  guide=pose(n)
  z=warp(img,chain(guide,move(l,t)),(r-l,b-t),True)
  put(QA/'ribs'/('%04d.png'%n),z)
  if n in [3357,3365,3368,3371,3373,3375,3377,3380,3384,3388,3392,3395,3397,3399]:
   grid(u8(255.*(np.maximum(U(z)-7.,0.)/248.)**.62),'ribs'+str(n),RECT,100,1530)
def yvals(n,x):
 a=load('ribs/%d.png'%n)
 return np.mean(a[:,x-RECT[0]-1:x-RECT[0]+2],axis=1)
def ribdata():
 out={}
 for n in samples(range(3352,3400)):
  raw=load('ribs/%d.png'%n)
  b,g,r=[U(a) for a in cv.split(raw)];y=U(np.arange(r.shape[0]))[:,None]+RECT[1]
  def analyze(test,x1,x2,step):
   vals=[]
   for x in range(x1,x2,step):
    m=test[:,x-RECT[0]]
    groups0=groups(U(m),.1,3,2)
    vals.append((x,[[t+RECT[1],b+RECT[1]] for t,b in groups0]))
   return vals
  spring=analyze((g>64)&(r-b>18)&(y>545),350,950,25)
  loop=analyze((g>39)&(r-b>17)&(y>797),1050,1350,20)
  forearm=analyze((g>45)&(y>667),1300,1919,20)
  out[str(n)]=[spring,loop,forearm]
 (QA/'shadebands.json').write_text(json.dumps(out))
if __name__=='__main__':make();ribdata()
