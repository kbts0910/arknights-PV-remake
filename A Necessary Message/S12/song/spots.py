from contact import *
def make():
 imgs={n:sample(n,v,0) for n,v in grab([4387,4416,4438,4449,4463,4469,4475,4509])}
 pixels=[material()[box(REGIONS[0])]]+list(imgs.values())
 for j in range(3):
  rows=[]
  for k in range(3):
   l,t,r,b=REGIONS[0]
   idx=3*j+k
   n=([0]+list(imgs))[idx]
   im=up(pixels[idx],(388,462))
   for x in range(1620,1905,40):
    px=round((x-l)*388/294)
    cv.line(im,(px,0),(px,461),(60,100,123),1)
    cv.putText(im,str(x),(px,13),0,.35,(87,215,242),1)
   for y in range(760,1098,40):
    py=round((y-t)*462/350)
    cv.line(im,(0,py),(387,py),(60,100,123),1)
    cv.putText(im,str(y),(3,py+11),0,.35,(87,215,242),1)
   cv.putText(im,str(n),(307,418),0,.55,(87,215,242),1)
   rows.append(im)
  dump('dots'+str(j),np.hstack(rows))
if __name__=='__main__':make()
