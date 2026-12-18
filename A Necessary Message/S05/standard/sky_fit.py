"""Register the lingering lower letters independently of the upper moves."""
from motion import *
from shared_type import TYPE
def letters():
 arr=[]
 templates=[(read(TYPE/name)[:,:,3].astype('float32')/255)[8:123,10:-11] for name in ('SkyThe.png','SkyWord.png')]
 for n,b in grab(range(1716,1802),False):
  values=[n]
  for i,x in enumerate([96,1048]):
   crop=b[677:938,x-6:x+templates[i].shape[1]+26,1]
   f=(c.GaussianBlur(crop,(51,51),9.).astype('float32')-crop)
   t=templates[i]
   score=c.matchTemplate(f,t,c.TM_CCOEFF_NORMED)
   y0,x0=np.unravel_index(np.argmax(score),score.shape)
   sy,sx=score.shape
   def parab(a,b,c):return 0. if abs(a-2*b+c)<1e-5 else .5*(a-c)/(a-2*b+c)
   u=parab(*score[y0,x0-1:x0+2]) if 0<x0<sx-1 else 0
   v=parab(*score[y0-1:y0+2,x0]) if 0<y0<sy-1 else 0
   values.extend([x0+u-16,677+y0+v-8,score[y0,x0]])
  arr.append(values)
 np.savetxt(R/'sky.csv',arr,delimiter=',',fmt='%.4f')
if __name__=='__main__':letters()
