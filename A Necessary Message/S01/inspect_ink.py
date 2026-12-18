from scan import *
import json
root=p/'ink'
root.mkdir(exist_ok=True)
src=json.loads((p/'v2/scene.json').read_text())
A=next(q for q in src['layers'] if q['name']=='A01_Ridge')
ks=np.array(A['keys'])
def camera(n):
 dx,dy,s=[float(np.interp(n,ks[:,0],ks[:,j])) for j in (1,2,3)]
 return dx,dy-256,s
def lift(n,im):
 return c.convertScaleAbs(im,alpha=1/max(.15,min((n-57)/43,1)))
def fix(im,n,x,y,w,h):
 dx,dy,s=camera(n)
 return c.warpAffine(im,np.array([[s,0,dx+x*s],[0,s,dy+y*s]]),(w,h),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP)
if __name__=='__main__':
 vals=[];rows=[]
 for n,im in readframes(75,223):
  t=lift(n,im)
  a=fix(t,n,710,180,600,383)
  x=a[100:281,:370]
  mini=c.resize(a,(230,144),interpolation=c.INTER_AREA)
  raw=t[88:355,70:625]
  if n>75:
   raw_delta=c.absdiff(raw,b).mean()
   fixed=c.absdiff(x,y).mean()
   vals.append((n,raw_delta,fixed,c.absdiff(c.GaussianBlur(x,(19,19),5),c.GaussianBlur(y,(19,19),5)).mean()))
  b=raw;y=x
  if 102<=n<220 and (n-102)%3==0:
   c.putText(mini,str(n),(2,138),0,.49,(10,10,123),1,c.LINE_AA)
   rows.append(mini)
 np.savetxt(root/'change.txt',vals,fmt='%.3f')
 c.imwrite(str(root/'ink.jpg'),np.vstack([np.hstack(rows[i:i+5]) for i in range(0,len(rows),5)]))
