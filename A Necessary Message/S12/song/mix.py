"""Calibrate the mixed exposure over the fist-to-portrait jump."""
from rig import *
def sample(mask,seed):
 q=U(gray(blur(seed,1.2)))
 a=mask[::4,::4]>0
 x,y=rectmap((0,0,1920,1080))
 return q[::4,::4][a],np.stack([x[::4,::4][a],y[::4,::4][a]],axis=-1)
def readat(frame,m,xy):
 src=transform(xy,inv(m)).astype(U)
 out=cv.remap(frame,src[:,0].reshape(-1,1) if len(src)<32000 else src[:,0].reshape(1,-1),src[:,1].reshape(-1,1) if len(src)<32000 else src[:,1].reshape(1,-1),cv.INTER_LINEAR)
 return out.ravel()
def mixpos(n,v,anchor,both):
 # Alternate affine registration and the mixing coefficient.
 pa,pb=both
 earlier,later=anchor
 aa=U(gray(blur(earlier,1.2)))
 bb=U(gray(blur(later,1.2)))
 mask=active('A',4375,v)*np.uint8(active('B',4382,v)>0)
 mask[::2]=0
 mask[:96]=0;mask[:,:364]=0;mask[:,1770:]=0;mask[964:,:]=0
 mask[::2]=mask[1::2]
 ref,xy=sample(mask,v)
 if len(ref)>30000:xy=xy[::2];ref=ref[::2]
 def values(a,b):
  x=readat(aa,chain(a,inv(pose('A',4375))),xy)
  y=readat(bb,chain(b,inv(pose('B',4379))),xy)
  valid=(x>7)&(y>7)
  color=ref-x;change=y-x
  hist=valid.astype(U)
  for e in range(2):
   w=float((change*hist)@color/max(1.,float((change*hist)@change)))
   temp=abs(ref-(x*(1.-w)+y*w))
   hist=valid/(1.+(temp/12.)**2)
  return float(np.sum(valid*np.minimum(temp,17.))/np.maximum(1.,valid.sum())),w
 print(n,'initial',values(pa,pb))
 for step in (9.,4.,2.,1.,.5):
  for j in ([0,1] if n<4378 else [1]):
   p=pa if j==0 else pb
   options=[]
   for u in range(-1,2):
    for c in range(-1,2):
     candidate=chain(move(u*step,c*step),p)
     score,w=values(candidate,pb) if j==0 else values(pa,candidate)
     options.append((score,w,candidate))
   choice=min(options,key=lambda row:row[0])[2]
   if j:pb=choice
   else:pa=choice
 score,w=values(pa,pb)
 print(n,'fit',round(score,4),round(w,5),'A',np.round(parts(pa)[:3],4),'B',np.round(parts(pb)[:3],4),flush=True)
 return pa,pb,w
def build():
 data={n:v for n,v in grab(range(4375,4380))}
 a=rawposes('A').copy();b=rawposes('B').copy();weights=[]
 for n in (4376,4377,4378):
  if n>4376:a[n]=sr(a[4376][0,0],-3107. if n==4377 else -3179.,486. if n==4377 else 481.)
  if n==4376:b[n]=sr(.87168,-585.,119.)
  pa,pb,w=mixpos(n,data[n],(data[4375],data[4379]),(a[n],b[n]))
  weights.append([n,w])
  a[n]=pa;b[n]=pb
 np.savetxt(str(QA/'mix.csv'),weights,delimiter=',',fmt='%.7f')
 for q,poses in [('A',a),('B',b)]:
  rows=[[k,*parts(m)[:3]] for k,m in poses.items()]
  np.savetxt(str(QA/('calibration_'+q+'.csv')),rows,delimiter=',',fmt='%.9f',header='n,s,x,y')
if __name__=='__main__':build()
