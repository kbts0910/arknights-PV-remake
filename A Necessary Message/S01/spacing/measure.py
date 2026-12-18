from getdata import *
def coord(n):
 b=n>=222;d=n-(230 if b else 80)
 return np.array([1034.8+1.675*d,202.8-.538*d] if b else [1862.-3.052*d+.00342*d*d,96.7+.468*d])
def measure(im,n):
 b=n>=222; xx=300 if b else 1340
 x,y=coord(n)
 Y,X=np.ogrid[:im.shape[0],:im.shape[1]]
 X=X+xx
 # Subject in a constrained ellipse around the clavicle.
 r=np.sqrt((((X-x+(16 if b else 12))/(74 if b else 52))**2)+(((Y-y+( -27 if b else -32))/(73 if b else 52))**2))
 w=(r<1)*np.clip((186.-im)/150.,0,1)
 W=w.sum()
 cx=np.sum(w*X)/W;cy=np.sum(w*Y)/W
 if b:
  # dry branch stem and right trunk 
  ly,lx=np.where((Y>202)&(Y<280)&(X>400)&(X<510)&(im<153))
  ry,rx=np.where((Y>=40)&(Y<222)&(X>1400)&(X<min(1800,1718+1.13*(342-n)))&(im<121))
  return np.array([cx,cy,W,np.median(lx)+xx,np.median(rx)+xx,np.quantile(rx,.1)+xx])
 pred=1744.-2.32*(n-152)
 # Curved first trunk leans to upper right; subtract the slope across y.
 radi=X+.43*(Y-165)
 valid=(im<163)&(radi>=pred-42)&(radi<pred+48)&(Y>=114)&(Y<=201)&(X>x+28)
 ty,tx=np.where(valid)
 down=(im<162)&(radi>=pred-36)&(radi<pred+28)&(Y>=164)&(Y<=262)
 peak=np.where(down)[0]
 return np.array([cx,cy,W,np.median(radi[valid]),np.quantile(peak,.96) if len(peak)>0 else np.nan,len(tx)])
if __name__=="__main__":
 for b in [False,True]:
  data=[]
  for n in times:
   if (not b and n<93) or (n>222)!=b:continue
   ref,new=[measure(x,n) for x in np.load(D/f'{n}.npy')]
   data.append([n,*ref,*new])
  a=np.array(data)
  np.savetxt(D/('B.csv' if b else 'A.csv'),a,fmt='%.3f',delimiter=',')
  x=a[:,1:7]-a[:,7:]
  print('frame  dx,dy  dArea  tree_dx  right_dx/trunk_dy   distance_delta')
  for i,row in enumerate(a):
   if b or i%2:continue
   print(int(row[0]),np.round([*x[i,:2],row[3]/row[9],*x[i,3:5],x[i,3]-x[i,0]],1))
  print('Median',np.nanmedian(x,axis=0))
