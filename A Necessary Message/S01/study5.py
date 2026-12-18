from pathlib import Path
import numpy as np,cv2 as c
D=Path('flurry')
c.setNumThreads(3)
def anchor(n):
 return np.rint([1035+1.675*(n-230),256+203-.538*(n-230)]).astype(int)-[119,46]
def read(path):
 v=c.VideoCapture(path)
 assert v.isOpened()
 v.set(1,290)
 crops=[]
 for n in range(290,362):
  ret,im=v.read()
  assert ret
  x,y=anchor(n)
  crops.append(im[y:y+199,x:x+223].copy())
 v.release()
 return np.stack(crops)
def draft():
 seq=np.stack([read(x) for x in ('../A Necessary Message.mp4','v4/Snowfield_01.mp4')],axis=1)
 np.save('flurry/study.npy',seq)
 sheets=[]
 for i in range(1,len(seq)):
  x,y=anchor(i+290)-anchor(i+289)
  sig=np.abs(seq[i-1,:,y+4:y+194,x+5:x+213,1].astype(float)-seq[i,:,4:194,5:213,1])
  print("%d"%(i+290),' '.join('%.2f'%d for d in [*sig[:,25:120,38:170].mean((1,2)),*sig[:,134:183,59:165].mean((1,2))]))
  if i+290<=351 and (i+290 in [294,296,299,302,306,309,312,315,319,321,324,325,326,327,328,330,331,333,335,337,339,340,342,343,345,347,349,350,351] or sig[0].mean()>2.9):
   row=np.hstack(seq[i])
   c.putText(row,str(i+290),(5,22),0,.57,(36,50,209),1,c.LINE_AA)
   sheets.append(row)
 while len(sheets)%3!=0:sheets.append(sheets[-1])
 for i in range(0,len(sheets),15):
  c.imwrite('flurry/look%d.jpg'%i,np.vstack([np.hstack(sheets[j:j+3]) for j in range(i,min(len(sheets),i+15),3)]),[c.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':draft()