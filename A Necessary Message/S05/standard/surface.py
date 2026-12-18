"""Collect clean local pigment samples from independently registered exposures."""
from exposure import *
from shared_type import TYPE
from functools import lru_cache
# Coordinates in the second portrait are measured at F1760.
X,Y,W,H=-12,78,1944,917
def crop(im,x,y,w,h):
 return im[y-Y:y-Y+h,x-X:x-X+w]
def mix(a,b,t):
 p=t[:,:,None] if t.ndim==2 else t
 return u8(a*(1-p)+b*p)
def polygon(shape,points):
 m=np.zeros(shape[:2],np.uint8)
 c.fillPoly(m,[np.int32(points)-np.array([[X,Y]],'int32')],255)
 return m
def area(shape,points,r=2.4):
 m=polygon(shape,points).astype('float32')/255.
 return c.GaussianBlur(m,(0,0),r)
def weights(im,x,y,alpha):
 h,w=alpha.shape
 dy=min(y+h,im.shape[0])-y
 if dy>0:im[y:y+dy,x:x+w][alpha[:dy]>12]=0
def collect():
 # Sample several registered windows, giving most weight to well-focused pigment.
 ids=[1724,1725,1726,1727,1728,1736,1741,1744,1757,1759,1760,1762,1765,1769,1770,1771]
 sky=np.loadtxt(R/'sky.csv',delimiter=',')
 cap=read(TYPE/'SkyCaption.png')[:,:,3]
 cap=c.dilate(cap,np.ones((5,4),'uint8'))
 lower=[c.dilate(read(TYPE/k)[:,:,3],np.ones((9,9),'uint8')) for k in ['SkyThe.png','SkyWord.png']]
 col=np.zeros((H,W,3),'float32')
 total=np.zeros((H,W),'float32')
 for n,b in grab(ids,False):
  u,v=points(n)
  part=c.warpAffine(b,np.float32([[1,0,-X-u],[0,1,-Y-v]]),(W,H),flags=c.INTER_CUBIC,borderMode=c.BORDER_REFLECT)
  free=np.ones((1080,1920),'uint8')
  free[:135]=0;free[946:]=0
  weights(free,1248,507,cap)
  for t in [509,546]:
   free[t:t+24,1247:(1472 if t==509 else 1399)]=0
   free[t:t+24,1498:1591]=0
  for j,left in enumerate([96,1048]):
   xx,yy=sky[n-1716,1+j*3:3+j*3].round().astype(int)
   weights(free,left+xx,yy,lower[j])
  if n>=1727:free[401:638,:491]=0
  if n>=1745:free[386:650,887:]=0
  ok=c.warpAffine(free,np.float32([[1,0,-X-u],[0,1,-Y-v]]),(W,H),flags=c.INTER_NEAREST,borderMode=c.BORDER_REFLECT)
  amount={1760:3.8,1759:.66,1762:.52,1765:.31,1769:.2,1770:.09,1771:.08}.get(n,.23)
  ok=ok.astype('float32')*amount
  col+=part*ok[:,:,None]
  total+=ok
 # Extrapolate beyond the moving gate using the nearest clean exposed edges.
 valid=total>.01
 valid_yx=np.where(valid)
 art=u8(col/np.maximum(.01,total[:,:,None]))
 for x in range(W):
  good=np.flatnonzero(valid[:,x])
  if len(good):
   y0=max(0,min(good[0]+1,len(valid)-1));y1=good[-1]
   if y0<83:art[:y0,x]=art[y0,x];valid[:y0,x]=True
   if y1>H-27:art[y1:,x]=art[y1,x];valid[y1:,x]=True
 # Restored pigment beneath interleaved type. No ink pixels in the sky bands.
 # Conservative continuation along the diagonal ribbon and the dark hem.
 for y in range(824,H-1):
  holes=np.flatnonzero(~valid[y])
  if not len(holes):continue
  ok=np.flatnonzero(valid[y])
  if len(ok):
   for j in range(3):art[y,holes,j]=np.interp(holes,ok,art[y,ok,j])
 cov=(~valid).astype('float32')
 fill=c.inpaint(art,np.uint8(~valid),5,c.INPAINT_NS)
 fill[840:]=mix(fill[840:],art[840:],cov[840:]*.72)
 mask=c.GaussianBlur((~valid).astype('float32'),(0,0),3.)
 fixed=mix(fill,c.GaussianBlur(fill,(5,5),1.0),mask)
 fixed[879:]=fixed[878:879]
 # Repair the bottom turn of the vermilion sash where the serif overlaps.
 coords=np.array([(1237,953),(1256,943),(1294,929),(1320,918),(1374,909),(1388,910),(1370,949),(1330,943),(1288,947),(1259,950),(1240,959)])
 red=area(fixed.shape,coords,2.1)
 patch=crop(fixed,1232,897,162,77)
 yy,xx=np.indices(patch.shape[:2])
 rgb=np.float32([59.,97.,215.])+np.sin(xx/14.-yy/4.)[:,:,None]*4.7+np.random.default_rng(516).normal(size=xx.shape)[:,:,None]*2.
 patch[:]=mix(patch,rgb,crop(red,1232,897,162,77)*unit((97-xx)/22.))
 return fixed,valid
if __name__=='__main__':
 a,valid=collect()
 save(R/'clothStudy.jpg',np.vstack([crop(a,32,369,440,271),crop(a,984,347,440,271),crop(a,1158,323,440,271)]))
 save(R/'lowerStudy.jpg',np.vstack([crop(a,30,689,472,273),crop(a,991,689,472,273)]))
 save(R/'imprint.jpg',fit(u8((1.-valid)*255),.5))
