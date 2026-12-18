POSES=[502,506,509,512,515,518,521,524,527,531,534,537,540,543,546,549,552,556,559,563,565,568,571,574,577,581,584,587,590,592,599]
from study import *
def annotate(im,start=0,step=50):
 b=im[:,start:start+500].copy()
 if start==0:b=cv.resize(im[:,:1000],(500,280),interpolation=cv.INTER_AREA)
 elif start==100:b=cv.resize(im[:,:1400],(700,280),interpolation=cv.INTER_AREA)
 y,x=b.shape[:2]
 z=b.copy()
 for j in range(0,y,step):
  cv.line(z,(0,j),(x-1,j),(72,37,241),1)
  for i in (2,x-34):
   cv.putText(z,str(j),(i,j-3),0,.44,(30,32,233),1,cv.LINE_AA)
 for i in range(0,x,step):
  cv.line(z,(i,0),(i,y-1),(211,117,23),1)
  for j in ([15,264,y-8] if start>100 else [16,y-9]):
   cv.putText(z,str(i),(i+2,j),0,.4,(191,100,31),1,cv.LINE_AA)
 b=cv.addWeighted(b,.67,z,.33,0)
 return b
def run():
 v=cv.VideoCapture(str(ROOT.parents[1]/'A Necessary Message.mp4'))
 v.set(1,502)
 refs=[]
 for n in range(502,600):
  assert v.grab()
  if n in POSES:
   im=v.retrieve()[1][256:816].copy()
   # Contrast equalization for review only.
   if n>556:
    g=np.interp(n,[556,563,571,577,581,584,587,590],[1.04,1.28,1.93,3.6,5,8,8,12])
    im=np.clip(224+(im.astype(float)-224)*g,0,255).astype(np.uint8)
   refs.append((n,im))
 v.release()
 for fn,start,nc,nr in [('lock',900,3,2),('cloth',100,2,4)]:
  pics=[]
  for n,im in refs:
   k=annotate(im,start)
   cv.putText(k,str(n),(8,42),0,.8,(20,75,218),2,cv.LINE_AA)
   pics.append(k)
  while len(pics)%(nc*nr):pics.append(np.zeros_like(pics[0]))
  for i in range(0,len(pics),nc*nr):
   buf=np.vstack([np.hstack(pics[j:j+nc]) for j in range(i,i+nr*nc,nc)])
   cv.imwrite(str(D/f'{fn}{i}.jpg'),buf,[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':run()
