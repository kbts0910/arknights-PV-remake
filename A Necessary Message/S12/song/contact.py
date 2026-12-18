"""Sample small material-coordinate strips to plan local repairs."""
from finder import *
REGIONS=[(1612,748,1906,1098),(2155,1172,2370,1522),(1388,106,1814,264)]
def sample(n,v,index):
 r=REGIONS[index];w,h=wh(r)
 m=chain(local('B' if n<4417 else 'C',n),move(*r[:2]))
 return warp(v,m,(w,h),True,cv.INTER_CUBIC)
def make():
 keys=[4379,4385,4394,4403,4411,4416,4425,4438,4450,4460,4467,4475,4492,4501,4507,4516]
 tiles=[]
 for n,v in grab(keys):
  t=[sample(n,v,k) for k in range(3)]
  p=np.hstack(t[:2]);bottom=np.zeros((158,p.shape[1],3),'uint8');bottom[:,:426]=t[2]
  cv.putText(bottom,str(n),(427,44),0,.68,(171,205,240),1,cv.LINE_AA)
  tiles.append(np.vstack([p,bottom]))
  if len(tiles)==4:
   dump('cuff%d'%n,np.vstack([np.hstack(tiles[j:j+2]) for j in [0,2]]));tiles=[]
if __name__=='__main__':make()
