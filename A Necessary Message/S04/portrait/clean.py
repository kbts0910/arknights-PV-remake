"""Registered votes recover the drawing under the title, flying leaf and annotations."""
from lens import *
import gc
TIMES=[1333,1336,1340,1344,1349,1353,1358,1363,1369,1375,1383,1391,1399,1407,1410,1412,1414,1416,1419,1421,1423,1425,1431,1438,1446,1454,1461,1467,1470,1472,1474,1475,1476]
def clear_edges(n,img):
 # The marginal cuts of the lens are not visible when there is no type.
 # Instead of cropping the captions out, reject their contrasting ink.
 keep=trusted(n)
 y=img[:,:,1]
 chroma=img[:,:,2].astype(U)-y
 upper=trusted(n,False)
 r=np.s_[397:687,:412]
 v=img[r]
 yy=y[r]
 space=(yy<85)|((yy<108)&(v[:,:,2]<114)&(v[:,:,0]<127))
 if 1409<=n<1426:space[:]=False
 if n>=1436:
  # THE does not touch the leftmost 78 pixels.
  space[:,:74]=False
 else:space[:,:19]=False
 rows=np.arange(397,687)[:,None]
 cols=np.arange(412)[None,:]
 cap=((rows>=516)&(rows<=548)&(cols>55))|((n<1400)&(rows>=483)&(rows<=509)&(cols>76))
 space|=cap&((yy>179)|(yy<91))
 if n<=1399:space|=(rows>=482)&(rows<550)&(cols>108)&(chroma[r]>21)
 # Avoid the steady white branch where possible.
 large=cv.dilate(space.astype('uint8'),None,iterations=2)
 keep[r]=upper[r]*(large==0)
 r=np.s_[392:688,1511:1920]
 v=img[r];yy=y[r];red=chroma[r]
 space=(yy<137)&(red<57)
 if n<1353 or 1409<=n<1429:space[:]=False
 elif n>=1436:space[:,347:]=False
 rows=np.arange(392,688)[:,None]
 cap=(rows>=514)&(rows<=550)
 dark_text=cap&(yy<198)&(red<69)
 space|=dark_text
 keep[r]=upper[r]*(cv.dilate(space.astype('uint8'),None,iterations=2)==0)
 return keep
def cast():
 ylist=[];keep=[]
 for n,v in grab(TIMES):
  m=clear_edges(n,v)
  a=align(v,n)
  valid=align(m,n,cv.INTER_NEAREST)
  ylist.append(a)
  keep.append(valid>127)
 return ylist,keep
def robust(views,keep):
 canvas=np.zeros((CH,CW,3),np.uint8)
 votes=np.zeros((CH,CW),np.uint8)
 # A darker order statistic suppresses overlying white powder on both edges.
 edge=fade(abs(X-955),587,871)
 for t in range(0,CH,24):
  r=np.s_[t:t+24]
  data=np.array([v[r] for v in views])
  take=np.array([v[r] for v in keep])
  g=data[:,:,:,1]
  a=np.where(take,g,255)
  count=np.sum(take,axis=0)
  votes[r]=count
  k=np.maximum(0,np.floor((count-1)*(.38-.19*edge[r])).astype(np.int32))
  pivot=np.take_along_axis(np.sort(a,axis=0),k[None],axis=0)[0]
  delta=g.astype(U)-pivot
  # Ignore occlusion and broad soft glints. Keep detail on either side of the selected colour.
  weight=take*clip(1.-(delta/np.where(delta<0,10.,13.))**2)
  den=np.maximum(weight.sum(axis=0),.00001)
  for j in range(3):canvas[r,:,j]=u8((weight*data[:,:,:,j]).sum(axis=0)/den)
 return canvas,votes
def nearest(a,hole):
 missing=hole.astype(np.uint8)
 _,labels=cv.distanceTransformWithLabels(missing,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
 choices=a[missing==0]
 v=a.copy();v[hole]=choices[labels[hole]-1]
 return v
def main():
 views,keep=cast()
 proto,n=robust(views,keep)
 del views,keep
 gc.collect()
 # Repair only the fine strokes with no observation. Edge extension remains outside the lens.
 valid=n>=1
 complete=nearest(proto,~valid)
 needed=np.zeros_like(n)
 for v in SPAN:
  t=align(trusted(v,False),v,cv.INTER_NEAREST)>0
  needed[t]=255
 hole=(~valid)&(needed>0)
 print('interior gaps',int(hole.sum()),flush=True)
 keep=hole.astype('uint8')
 if hole.sum()>0:
  # Identify narrow and compact lettering voids. Larger areas are revisited by separate material passes.
  complete=cv.inpaint(complete,keep,4,cv.INPAINT_TELEA)
 put(QA/'votes.png',n);put(QA/'study.png',complete)
 dump('backing',cv.resize(complete,(1584,768),interpolation=cv.INTER_AREA))
 z=u8(255*(1.-np.exp(-n.astype(U)/10)))
 z=cv.cvtColor(z,cv.COLOR_GRAY2BGR)
 z[hole]=(0,0,255);dump('support',z)
if __name__=='__main__':main()
