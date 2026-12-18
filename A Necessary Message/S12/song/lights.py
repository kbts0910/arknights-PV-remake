"""Near-field light flecks against the dark ridge and the distant sky."""
from thorn import *
def scout():
 stamps=[4417,4418,4420,4421,4425,4429,4434,4439,4445,4449,4456,4461,4466,4470,4474,4477,4482,4487,4492,4497,4501,4504,4506,4510,4515,4518,4520]
 for n,v in grab(stamps):
  native=local('C',n)
  q=warp(material(),native,SIZE)
  x,y=screen()
  diff=U(gray(v))-U(gray(q))
  mask=(gray(v)>206)&(diff>68.)
  mask&=~((x>669)&(x<1390)&(y>281))
  mask&=~((x>1150)&(y<363))
  ids,labels,stat,centroid=cv.connectedComponentsWithStats(np.uint8(mask))
  keep=np.argsort(-stat[1:,-1])+1
  hit=[]
  for i in keep[:7]:
   if stat[i,4]<100:continue
   a,b=centroid[i]
   xb,yb=screen_to(U([a,b]),'C',n)
   hit.append([round(a),round(b),round(xb),round(yb),int(stat[i,4])])
  print(n,hit,flush=True)
if __name__=='__main__':scout()
