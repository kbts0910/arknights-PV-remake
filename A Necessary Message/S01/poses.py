from scan import *
strips=[]
for n,im in readframes(57,351):
 if n in [100,142,210,245,342]:c.imwrite(str(p/f'key{n}.jpg'),im,[c.IMWRITE_JPEG_QUALITY,95])
 if n<225:
  x=int(1675-3.32*(n-142))
  if x>1850 or (n%6!=0): continue
  y=int(152+0.46*(n-142));h=122
 else:
  x=int(1020+1.72*(n-225))
  if n%4:continue
  y=220;h=180
 k=c.resize(im[y-h//2:y+h//2,x-h//2:x+h//2],(146,146))
 c.putText(k,str(n),(3,140),c.FONT_HERSHEY_SIMPLEX,.5,(0,0,200),1,c.LINE_AA)
 strips.append(k)
while len(strips)%9:strips.append(strips[-1])
c.imwrite(str(p/'poses.jpg'),np.vstack([np.hstack(strips[i:i+9]) for i in range(0,len(strips),9)]))