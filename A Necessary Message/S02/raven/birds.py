from source import *
BEATS=[605,606,609,612,615,616,618,621,622,624,627,631,634,638,641,643,647,649,652,656,659,663,666,668,672,674,677,681,685,688,690,693,697,699,702,706,710]
def finder():
 for n,im in grab(BEATS):
  # Multiple dark regions: separated from the lawn
  y=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
  mask=cv.GaussianBlur(y,(5,5),1)< (177 if n<=619 else 161 if n<=641 else 113 if n<=661 else 86)
  filled=cv.morphologyEx(mask.astype('uint8'),cv.MORPH_CLOSE,np.ones((13,13),'uint8'))
  cnt,labels,boxes,_=cv.connectedComponentsWithStats(filled)
  print(n,end=':')
  for i in np.argsort(boxes[:,4])[::-1]:
   x,a,w,h,s=boxes[i]
   if i==0 or s<55:continue
   if n>641 and s<100:continue
   print(f' {x},{a}:{x+w},{a+h}',end='')
  print()
if __name__=='__main__':finder()