import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent
S=D.parent
sys.path[:0]=[str(S),str(S.parent/'.tools')]
from scan import *
layers=json.loads((S/'scene.json').read_text())['layers']
rocks,sword=[i for i in layers if i['name'] in ('B05_Rocks','B06_Sword')]
def rgba(l):return c.imread(str(S/l['file']),-1)
def pose(l,n):
 t=np.array(l['keys'])
 return [np.interp(n,t[:,0],t[:,i]) for i in [1,2,3,4]]
def stabilise(im,l,n):
 x,y,s,a=pose(l,n)
 mat=np.array([[s,0,x],[0,s,y-256]])
 h,w=rgba(l).shape[:2]
 return c.warpAffine(im,mat,(w,h),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP,borderMode=c.BORDER_REPLICATE)
shapes={l['name']:rgba(l).shape[:2] for l in (rocks,sword)}
def stab(im,l,n):
 x,y,s,a=pose(l,n)
 mat=np.array([[s,0,x],[0,s,y-256]])
 h,w=shapes[l['name']]
 return c.warpAffine(im,mat,(w,h),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP,borderMode=c.BORDER_REPLICATE)
def profile():
 prev=None
 for n,frame in readframes(222,327):
  g=frame[:,:,1]
  r=stab(g,rocks,n)
  s=stab(g,sword,n)
  items=[r[375:522,310:749],r[28:304,755:915],r[28:304,640:755],s[30:172,:108],s[180:355,62:108]]
  if prev is not None:
   diff=np.round([c.absdiff(q,v).mean() for q,v in zip(prev,items)],1)
   if diff.max()>4:print(n,diff,'d',*[np.count_nonzero(im<145) for im in items[2:4]])
  prev=items
if __name__=='__main__':profile()
