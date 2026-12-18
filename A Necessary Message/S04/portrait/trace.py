from lens import *
def shift(n):
 return -.372*(n-1412+sum(1 for h in HOLD if n<h<=1412)-sum(1 for h in HOLD if 1412<h<=n))
def matte(v,bg):
 col=v.astype(U)
 bg=bg.astype(U)
 d=255.-bg
 diff=col-bg
 # Ruling pigment is warm white. Subtract the static art without assuming it is neutral.
 den=np.maximum(np.sum(d*d,2),380)
 a=clip(np.sum(d*diff,axis=2)/den)
 a*=fade(col[:,:,1]-bg[:,:,1],1.,9.)
 return a
def explore():
 raw=load('clean.png');lst=[]
 for n,v in grab([1329,1338,1344,1364,1386,1412,1421,1439,1451,1462,1476]):
  bg=project(raw,n)
  twins=[]
  for k in range(2):
   a=v[132:948,0:337] if k==0 else v[132:948,1583:][:,::-1]
   c=bg[132:948,0:337] if k==0 else bg[132:948,1583:][:,::-1]
   p=matte(a,c)
   twins.append(p)
  x,z=twins
  # Estimate bilateral displacement in both directions.
  s=cv.matchTemplate(blur(z,2),blur(x,2)[104:-100,58:-53],cv.TM_CCOEFF_NORMED)
  _,q,_,(dx,dy)=cv.minMaxLoc(s)
  print(n,round(shift(n),1),round(q,3),dx-58,dy-104)
  if n in [1329,1364,1412,1451]:
   j=np.hstack([u8(c*255) for c in [x,z]])
   lst.append(area(j,(352,426)))
 dump('twins',np.hstack(lst))
if __name__=='__main__':explore()
