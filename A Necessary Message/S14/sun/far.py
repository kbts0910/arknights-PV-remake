"""Recover the distant lip of snow, independent of the near plane."""
from .meters import *
def shift(n):
 y0=point(n,960.,578.,.23)[1]
 if y0<26:return np.nan
 p=frame(n)
 centers=np.arange(359,1816,32)
 x=np.arange(1920)
 m=top('Snow',x)
 q=c.GaussianBlur(p[int(y0)-28:int(y0)+26,:,2].astype('float32'),(35,5),9.5,sigmaY=1.4)
 out=[]
 for u in centers:
  if abs(u-982.)<476. and u>851. and u<1257.:continue
  a=q[:,u]
  v=point(n,u,m[u]+2.,.25)[1]
  power=a[:-3]-a[3:]
  yy=np.arange(len(power))+int(y0)-26.5
  k=power-((yy-v)/3.25)**2
  i=np.argmax(k)
  w=unit((power-1.1)/27.)**2*ease(abs(np.arange(len(k))-i),4.,2.)
  if w.sum()>.063:
   out.append((u,(yy*w).sum()/w.sum(),power[i]))
 return np.array(out).reshape(-1,3)
def solve():
 raw=[];res=[]
 for n in range(4907,5114,2):
  a=shift(n)
  raw.append(np.column_stack([np.full(len(a),n),a]))
 data=np.vstack(raw)
 ref=np.loadtxt(S/'bundle.csv',delimiter=',')
 np.savetxt(S/'bank_points.csv',data,fmt='%.4f',delimiter=',')
 k=np.arange(.06,.79,.01)
 for u in np.unique(data[:,1]):
  s=data[data[:,1]==u]
  if len(s)<23:continue
  y0=s[(s[:,0]>=4954)&(s[:,0]<=4976),2]
  l=np.median(y0) if len(y0) else 578.
  ys=np.arange(560.,593.,.25)
  h,v=np.meshgrid(k,ys)
  err=[]
  for n,_,y,p in s:
   x0=960.+(u-960.)*(1.-h*eye(int(n))[1])
   x3,y3=project(int(n),x0,v,h)
   err.append(y3-y)
  score=np.mean(np.log1p(np.asarray(err)**2),0)
  i,j=np.unravel_index(score.argmin(),score.shape)
  res.append([u,ys[i],k[j],len(s),np.exp(score[i,j])-1.])
 print('UV Y depth N residual',np.array(res).round(3),flush=True)
 np.savetxt(S/'bank_fit.csv',np.array(res),fmt='%.6f',delimiter=',')
if __name__=='__main__':solve()
