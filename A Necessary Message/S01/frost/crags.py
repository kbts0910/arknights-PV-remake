from .guide import *
from Studio.layers import Stack,Scene,state
R=next(o for o in obs if o['name']=='B05_Rocks')
B=next(o for o in obs if o['name']=='B06_Sword')
def probe():
 prev=None;rows=[];pts=[]
 for n,im in grab(range(221,356)):
  a=im[:,:,-2]
  if prev is not None:
   d=c.absdiff(a,prev)
   pts.append([n,d.mean(),d[:308,1450:].mean(),d[343:,1110:].mean(),d[49:407,1760:].mean()])
  if n in [224,227,231,234,242,254,268,277,293,307,313,318,325,331,334,337,340,343,346,349]:
   p=im.copy()
   rx,ry,rs,*_=state(R['keys'],n)
   bx,by,bs,*_=state(B['keys'],n)
   for x in range(0,1440,100):
    x1=round(rx+rs*x)
    if x1>=1920:break
    p[:,x1]=p[:,x1]//2+[79,39,71]
    c.putText(p,str(x),(x1-16,297),0,.72,(83,55,177),2,c.LINE_AA)
   for x in [0,50,100,150]:
    x1=round(bx+bs*x)
    if x1>=1920:break
    p[:,x1]=p[:,x1]//2+[16,59,99]
   for y in range(0,600,100):
    y1=round(ry-256+y*rs)
    if 0<=y1<560:p[y1]=p[y1]//2+[89,49,69]
   c.putText(p,str(n),(920,60),0,1.2,(18,22,170),2,c.LINE_AA)
   rows.append(fit(p[:,800:],.528))
   if len(rows)==4:
    save(E/f'rock_{n}.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in [0,2]]));rows=[]
  prev=a
 np.savetxt(E/'cuts.csv',pts,fmt='%.5f',delimiter=',')
 print([[int(r[0]),round(float(r[1]),1),round(float(r[2]),1)] for r in pts if r[2]>3])
 print([(q['name'],read(D/q['file']).shape) for q in [R,B]])
if __name__=='__main__':probe()
