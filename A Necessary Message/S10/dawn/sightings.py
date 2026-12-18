"""Motion guides for twelve families of silhouettes on a high-key sky."""
from .plate import *
def data(n):
 q=frame(n)
 b,g,r=c.split(q)
 w=c.addWeighted(g,.68,r,.32,0)
 small=c.resize(w,(640,272),interpolation=c.INTER_AREA)
 roof=c.morphologyEx(small,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(41,41)))
 shadow=c.resize(c.GaussianBlur(roof,(0,0),1.5),(1920,816),interpolation=c.INTER_CUBIC).astype('float32')
 d=c.GaussianBlur(shadow-w,(0,0),1.18)
 forbidden=avoid(n,8 if n<3891 else 22)
 d[forbidden>0]=0
 d[:28]=0;d[-20:]=0;d[:,:33]=0;d[:,-32:]=0
 return d
def regions(n,d):
 # Locate contiguous silhouettes in the letter-free part of the image.
 y,x=np.indices(d.shape,'float32')
 threshold=(10. if n<3792 else 16.)+4.*unit((y-357.)/148.)-6.*unit((235.-y)/90.)
 m=(d>threshold).astype('uint8')
 m=c.morphologyEx(m,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(4,4)))
 ct,labels,boxes,centres=c.connectedComponentsWithStats(m)
 out=[]
 for i in range(1,ct):
  x,y,w,h,sz=map(int,boxes[i])
  if sz<94 or min(w,h)<5:continue
  u,v=map(float,centres[i])
  valid=labels[y:y+h,x:x+w]==i
  level=d[y:y+h,x:x+w][valid]
  if max(w,h)>337:continue
  thick=(np.sum(valid,axis=1)).astype(float)
  mid=float(np.argmax(gaussian_filter1d(thick,3.)))+y
  out.append([n,x,y,w,h,u,v,mid,sz,float(np.mean(level)),float(np.percentile(level,97))])
 return out
def measure():
 out=[]
 for n in range(3712,3912):
  f=data(n)
  boxes=regions(n,f)
  out.extend(boxes)
  if n%9==0:
   a=c.cvtColor(u8(f*4.),c.COLOR_GRAY2BGR)
   for _,x,y,w,h,*_ in boxes:
    c.rectangle(a,(x,y),(x+w,y+h),(101,193,223),1)
   save(Q/f'live_{n}.jpg',a)
   print(n,len(boxes),flush=True)
 np.savetxt(Q/'sightings.csv',out,delimiter=',',fmt='%.4f',header='frame,x,y,w,h,cx,cy,body,size,mean,max')
if __name__=='__main__':measure()
