"""Separate the dark wings from luminous moving cloud banks.
First pass measures translation and scale of the cloud highlights."""
from .exposure import *
def resized(im,s=.5):
 return c.resize(im,None,fx=s,fy=s,interpolation=c.INTER_AREA)
def clouds(n):
 # The strongest highlights carry the cloud motion; the engraved type is
 # masked in the second pass once its motion has been registered.
 raw=resized(frame(n))
 v=(raw[:,:,0].astype('float32')*.79+raw[:,:,1].astype('float32')*.21)
 sm=c.GaussianBlur(v,(0,0),.78)
 base=c.GaussianBlur(sm,(0,0),7.1)
 glow=u8(81.+(sm-base)*2.55)
 z=(sm>74.)&(sm<241.)&(v>55.)&(sm>base-11.)
 y,x=np.indices(v.shape)
 z&=((x>693)|(x<216))&(x>49)&(x<897)&(y>=35)&(y<=390)
 return glow,z.astype(np.uint8)
def compare(n,m):
 a,A=clouds(n);b,B=clouds(m)
 st=c.goodFeaturesToTrack(a,350,.028,5,mask=A,blockSize=7)
 if st is None:return []
 en,ok,error=c.calcOpticalFlowPyrLK(a,b,st,None,maxLevel=3,winSize=(25,25))
 ret,ok2,err=c.calcOpticalFlowPyrLK(b,a,en,None,maxLevel=3,winSize=(25,25))
 keep=(ok2[:,0]>0)&(ok[:,0]>0)&(np.linalg.norm(st-ret,axis=2)[:,0]<.67)&(error[:,0]<24)
 p=st[keep,0]*2.+.5;q=en[keep,0]*2.+.5
 if len(p)<3:return []
 t,good=c.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.7)
 if t is None:return []
 same=good[:,0]>0
 score=len(q);frac=same.sum()/len(q)
 disp=q-p
 dx,dy=np.median(disp[same],axis=0)
 return [n,m,score,frac,dx,dy,*t.ravel()]
def table():
 h=[]
 for n in range(3713,3912):
  r=compare(n-1,n)
  if not r:continue
  h.append(r)
  if n%20==0:print('flow',n,flush=True)
 np.savetxt(Q/'highlight.csv',np.asarray(h),delimiter=',',fmt='%.6f')
 print(np.round(np.asarray(h)[::10,:6],3))
def shoal(n):
 # Inspect the shape and contrast of ink silhouettes against the sky.
 q=frame(n)
 gray=c.addWeighted(q[:,:,1],.70,q[:,:,2],.3,0)
 b=resized(gray,.25)
 field=c.morphologyEx(b,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(27,27)))
 field=c.GaussianBlur(field,(0,0),1.4)
 d=c.resize(field,(1920,816),interpolation=c.INTER_CUBIC).astype('float32')-gray
 dark=unit((d-4.)/31.)
 save(Q/f'relief_{n}.jpg',u8(dark*255.))
def cast(ids):
 for n in ids:shoal(n)
if __name__=='__main__':
 cast([3725,3749,3770,3801,3817,3839,3857,3880,3891])
 table()
