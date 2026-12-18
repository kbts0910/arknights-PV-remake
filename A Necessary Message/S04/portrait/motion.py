"""Measure the cream petal in front of the coat and the border illumination."""
from lens import *
def predict(n):
 taps=[1327,1346,1366,1386,1412,1432,1450,1476]
 return np.interp(n,taps,[1281,1236,1124,1077,956,895,835,753]),np.interp(n,taps,[652,654,683,705,779,799,819,836])
def locator(n,im,back):
 cx,cy=predict(n)
 l=max(1,int(cx)-185);r=min(W,int(cx)+185);t=int(cy)-119;b=min(947,int(cy)+119)
 win=np.s_[t:b,l:r]
 val=im[win].astype(U)
 paper=back[win].astype(U)
 # Look for the pale heart on the dark sleeve.
 ok=(val[:,:,1]>211)&(val[:,:,2]>218)&(val[:,:,0]>182)&((val[:,:,1]-paper[:,:,1])>56)
 cnt,lab,rect,cent=cv.connectedComponentsWithStats(cv.morphologyEx(ok.astype('uint8'),cv.MORPH_CLOSE,np.ones((5,5),'uint8')))
 candidates=[]
 for i in range(1,cnt):
  x,y,w,h,s=rect[i]
  if s<43 or w>130 or h>110:continue
  dx,dy=cent[i];u=dx+l;v=dy+t
  score=s*np.exp(-((u-cx)/85)**2-((v-cy)/88)**2)
  candidates.append([score,u,v,x+l,y+t,w,h,s])
 if not candidates:return [0,cx,cy,0,0,0,0,0]
 return max(candidates,key=lambda q:q[0])
def leftmatte(n,v,clean):
 a=v[132:948,:367].astype(U)
 bg=clean[132:948,:367].astype(U)
 alpha=clip((a[:,:,1]-bg[:,:,1]-5.)/np.maximum(255.-bg[:,:,1],42.))
 if n<=1332:alpha[:]*=.97
 alpha[347:373,113:]=0;alpha[390:418,63:]=0
 alpha[:,332:]=0
 return alpha
def measure():
 raw=load('clean.png')
 coords=[];bands=[];marks=[]
 for n,im in grab(SPAN):
  back=project(raw,n)
  loc=locator(n,im,back)
  coords.append([n,*loc])
  if n%10==0:print(n,[int(q) for q in loc],flush=True)
  bands.append(np.concatenate((area(im[:132],(48,44)),area(im[948:],(48,44))),axis=0))
  m=leftmatte(n,im,back)
  marks.append(u8(m*255))
 np.savetxt(str(QA/'petal.csv'),coords,fmt='%.4f',delimiter=',',header='n,score,cx,cy,x,y,w,h,pixels')
 np.savez_compressed(str(QA/'rim_samples.npz'),a=np.array(bands),b=np.array(marks))
 sample=[1328,1332,1341,1359,1376,1396,1412,1433,1456,1476]
 dump('twig_motion',np.hstack([area(marks[n-1327],(173,384)) for n in sample]))
 dump('twig_shape',np.hstack([u8(np.percentile(marks,q,axis=0)) for q in [10,30,60,80,95]]))
if __name__=='__main__':measure()
