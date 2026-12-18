from pathlib import Path
import numpy as np,cv2 as c,sys
def frames(times,sz=468,cols=3,fn='test',origin=256,h=560):
 v=c.VideoCapture('A Necessary Message.mp4')
 v.set(1,min(times));out=[]
 for n in range(min(times),max(times)+1):
  assert v.grab(),n
  if n not in times:continue
  f=v.retrieve()[1][origin:origin+h]
  a=c.resize(f,(sz,round(sz*h/1920)),interpolation=c.INTER_AREA)
  a=c.copyMakeBorder(a,0,19,0,0,c.BORDER_CONSTANT,value=(24,24,24))
  c.putText(a,'%d   %.2f s'%(n,n/25),(7,a.shape[0]-5),0,.45,(215,215,219),1,c.LINE_AA)
  out.append(a)
 v.release()
 while len(out)%cols:out.append(np.zeros_like(a))
 c.imwrite('Session08/'+fn+'.jpg',np.vstack([np.hstack(out[k:k+cols]) for k in range(0,len(out),cols)]),[c.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':frames(list(map(int,sys.argv[2:])),fn=sys.argv[1])