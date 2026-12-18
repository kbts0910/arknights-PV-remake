"""Follow two independent depths of blowing snow and their asymmetric stop."""
from glow import *
TRACKS={
 'edge':(0,1705,270,90,62),
 'stake':(0,1600,741,31,40),
 'spine':(0,1602,676,35,46),
 'glint':(0,1629,621,30,39),
 'veil':(0,1849,399,83,106),
 'bloom':(0,1732,562,86,87),
 'hem':(0,1289,578,61,48),
 'seam':(0,1288,450,42,46),
 'ash':(0,555,505,39,31),
 'ash2':(0,579,595,32,42),
 'sweep':(1,1682,547,118,78),
 'drift':(1,660,481,72,60),
 'wet':(1,487,524,77,68),
 'kiss':(1,512,568,62,46),
 'lash':(1,476,410,93,52),
 'arm':(1,465,439,78,51),
 'trail':(1,277,709,69,58),
}
def broad(a):
 return c.GaussianBlur(a.astype('float32'),(5,5),1.1)
def signal(a,b):
 return broad(c.subtract(a[:,:,1],b[:,:,1]))
def estimate(n,i):
 t=age(n)
 if i==0:
  stop=min(t,age(3211))
  return -.816*stop, .451*stop+.676*t
 return -2.648*t,1.705*t

def peak(z):
 i,j=np.unravel_index(np.argmax(z),z.shape)
 def f(v):
  a,b,c=v
  return .5*(a-c)/(a-2*b+c) if abs(a-2*b+c)>.00001 else 0.
 dx=f(z[i,j-1:j+2]) if j>0 and j<z.shape[1]-1 else 0.
 dy=f(z[i-1:i+2,j]) if i>0 and i<z.shape[0]-1 else 0.
 return z[i,j],j+dx,i+dy

def sample(src,ref,n,lane,x,y,w,h):
 dx,dy=estimate(n,lane)
 x-=w//2;y-=h//2
 l=round(x+dx);t=round(y+dy)
 if l<0 or t<0 or l+w>1920 or t+h>816:return [0.,dx,dy]
 l=max(0,l-28);t=max(0,t-32)
 field=src[t:t+h+64,l:l+w+56]
 template=ref[y:y+h,x:x+w]
 q=c.matchTemplate(field,template,c.TM_CCORR_NORMED)
 v,cx,cy=peak(q)
 return [v,cx+l-x,cy+t-y]
def paths():
 p=Paper()
 ref=signal(active(3144),p.base(3144))
 rows=[]
 for n,b in frames([m for m,end in takes()]):
  a=signal(b,p.base(n))
  row=[n]
  for name,desc in TRACKS.items():row.extend(sample(a,ref,n,*desc))
  rows.append(row)
  if n%30==0:print(n,np.round(row[1:4],2),np.round(row[31:34],2),flush=True)
 np.savetxt(R/'parallax.csv',rows,delimiter=',',fmt='%.5f',header=','.join(['n']+[k+'_'+v for k in TRACKS for v in ['quality','x','y']]),comments='')
if __name__=='__main__':paths()
