"""Measure the moving baseline and set a single two-word stencil in a train of echoes."""
from .ink import *
from scipy.ndimage import median_filter
def tone(a,rgb):
 k=np.empty((*a.shape,4),'uint8');k[:,:,:3]=rgb;k[:,:,3]=u8(a*255)
 return k
def dark(im):
 b,g,r=c.split(im.astype('float32'))
 return unit((46.-g)*.044)*unit((r-b+22.)*.092)*unit((r-g+17.)*.102)
def banner(n):
 # Restrict the search to the two word boxes, suppressing the narrow black ribbon.
 p=sample(n)[132:948,992:1686]
 m=dark(p)
 m[:,346:539]=0.
 return m
def stencil():
 a=[]
 for n,top in ((1616,295),(1617,295),(1618,295),(1619,296)):
  k=banner(n)
  for step in [0,382]:
   y=top+step-132-5
   a.append(k[y:y+138])
 mat=np.median(a,0)
 mat[:,:6]=0;mat[:,-5:]=0;mat[:4]=0;mat[-4:]=0
 mat[:,341:545]=0
 return mat
def measurements():
 mask=stencil()
 save(R/'Rise.png',u8(mask*255))
 rows=[]
 for n in range(1585,1644):
  m=banner(n)
  edge=c.Sobel(m,-1,0,1)
  dy=c.Sobel(mask,-1,0,1)
  sc=c.matchTemplate(m,mask,c.TM_CCORR_NORMED)[:,0]
  score=c.matchTemplate(edge,dy,c.TM_CCORR_NORMED)[:,0]
  ck=c.matchTemplate(m,mask,c.TM_CCORR)[:,0]/(mask**2).sum()
  id=np.argsort(-score)
  ps=[]
  for j in id:
   if any(abs(p[0]-j-132)<3 for p in ps):continue
   ps.append([int(j+132),round(float(score[j]),3)])
   if len(ps)>=6:break
  if n%3==0 or n<=1589 or n>=1638:print(n,ps,flush=True)
  rows.append([sc,score,ck])
 np.save(R/'rises.npy',np.array(rows))
def find_sky():
 for name,X in [('The',96),('Word',1048)]:
  asset=read(ROOT/f'S05/standard/type/Sky{name}.png')[:,:,3].astype(np.float32)/255.
  rows=[]
  for n in range(1681,1716):
   x=X-89;y=388
   p=sample(n)[y:680,x:x+asset.shape[1]+216]
   mask=dark(p)
   score=c.matchTemplate(mask,asset,c.TM_CCORR_NORMED)
   _,v,_,(i,j)=c.minMaxLoc(score)
   def parabola(a,b,d):return .5*(a-d)/(a+d-2*b+1e-7)
   di=parabola(*score[j,i-1:i+2]) if 0<i<score.shape[1]-1 else 0
   dj=parabola(*score[j-1:j+2,i]) if 0<j<score.shape[0]-1 else 0
   rows.append([n,x+i+float(di),y+j+float(dj),v])
  np.savetxt(R/f'Sky{name}.csv',rows,fmt=['%d','%.3f','%.3f','%.3f'],delimiter=',')
  print(name,np.round(rows[4::3],2).tolist(),flush=True)
if __name__=='__main__':measurements();find_sky()
