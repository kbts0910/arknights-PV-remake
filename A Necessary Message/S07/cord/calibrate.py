"""Estimate transport beneath the aperture from the silhouette and the painted fill independently."""
from .study import *
def still():
 guide=np.zeros((816,1920,4),np.float32)
 for n in range(2691,2869,5):
  im=src(n);active=c.erode(white(im).astype('uint8'),np.ones((11,11),'uint8'))
  guide[:,:,:3]+=im*active[:,:,None]
  guide[:,:,3]+=active
 q=u8(guide[:,:,:3]/np.maximum(guide[:,:,3:],1.))
 bad=(guide[:,:,3]<8).astype('uint8')
 reduced=c.resize(guide,(240,102),interpolation=c.INTER_AREA)
 sky=u8(reduced[:,:,:3]/np.maximum(reduced[:,:,3:],1.))
 sky=c.inpaint(sky,(reduced[:,:,3]<6).astype('uint8'),5,c.INPAINT_NS)
 tint=c.resize(c.GaussianBlur(sky,(0,0),2.),(1920,816),interpolation=c.INTER_CUBIC)
 # Matte tooth. Highlights are soft and irregular, and do not travel with the print.
 paper=c.GaussianBlur(np.where(bad[:,:,None]>0,tint,q),(0,0),3.5)
 base=c.addWeighted(paper,.76,tint,.24,0)
 save(D/'paper.png',base)
 print('paper',bad.mean(),base.mean(axis=(0,1)),flush=True)
@functools.lru_cache(1)
def paper():return read(D/'paper.png')
def matte(n):
 im=src(n)
 b,g,r=c.split(im.astype('int16'));pb,pg,pr=c.split(paper().astype('int16'))
 lift=pb-b
 a=unit((lift.astype('float32')-32.)/77.)
 a=np.maximum(a,unit((r-b-42.).astype('float32')/113.))
 return a
def align(old,new):
 # Column strips normal to the horizontal edges of the mask. Search for travel
 # in 0.05 px steps by inverse sampling the previous silhouette.
 y,x=np.where((abs(c.Sobel(old,c.CV_32F,0,1,ksize=3))>.96))
 mask=(y>48)&(y<780)
 y=y[mask];x=x[mask]
 d=np.arange(-9,25)
 val=new[y[:,None]-d[None],x[:,None]]
 bridge=val-old[y,x,None]
 err=np.mean(np.abs(bridge),0)
 ix=int(np.argmin(err))
 best=d[ix]
 if ix>0 and ix+1<len(d):
  z=err[ix-1:ix+2]
  best+=0
  off=.5*(z[0]-z[2])/max(.0001,z[0]-2.*z[1]+z[2])
 else:off=0
 dx=new[y-best,x].copy()
 k0=ix+(1 if off>=0 else -1)
 current=val[:,ix];shift=val[:,k0]-current
 fit=(old[y,x]-current)
 d=float(best+(1 if off>=0 else -1)*(shift@fit)/(shift@shift+1e-5))
 delta=err[ix]-off*.25*(err[ix-1]-err[ix+1]) if ix and ix+1<len(err) else err[ix]
 return d,float(delta)
def test():
 rows=[]
 for n in range(2690,2870):
  a=matte(n)
  if n>2690:
   d,v=align(old,a)
   b=src(n-1)
   # Compare the motion of the silhouette and the motion of the interior pigment.
   margin=c.erode((a>.92).astype('uint8'),np.ones((19,19),'uint8'))
   yy,xx=np.where(margin[:786])
   yy=yy[::29];xx=xx[::29]
   fixed=src(n)[yy,xx,:].astype(np.float32)
   shifted=b[np.clip(yy+round(d),0,815),xx].astype('float32')
   diff=(np.abs(fixed-b[yy,xx]).mean(),np.abs(fixed-shifted).mean())
   rows.append((n,d,v,*diff))
  old=a
 np.savetxt(Q/'speed.csv',np.array(rows),delimiter=',',fmt='%.5f')
 print('steps',np.round(np.percentile(np.array(rows)[:,1:],[10,50,80,90,95],axis=0),3),flush=True)
 print('changes',[(n,round(d,2),round(v,3)) for n,d,v,_,_ in rows if v>.15 or d<1.],flush=True)
if __name__=='__main__':still();test()
