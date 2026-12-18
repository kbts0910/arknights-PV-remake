"""Exposure and ribbon inspection in the four local registration systems."""
from brush import *
def compare(e,tag,id,rect,rows,w=340,c=3,stride=50,bias=.7):
 l,t,r,b=rect;tiles=[]
 for n in rows:
  q,v=e.sample(n,attached('B',id),rect)
  a=u8(255.*(np.maximum(0.,q.astype(U)-7.)/248.)**bias)
  a[v]=[30,19,11]
  if stride>0:
   for x in range((l+stride-1)//stride*stride,r,stride):cv.line(a,(x-l,0),(x-l,b-t),(70,51,62),1)
   for y in range((t+stride-1)//stride*stride,r,stride):cv.line(a,(0,y-t),(r-l,y-t),(70,51,62),1)
  tiles.append(block(a,n,w))
 while len(tiles)%c:tiles.append(np.zeros_like(tiles[0]))
 dump(tag,np.vstack([np.hstack(tiles[j:j+c]) for j in range(0,len(tiles),c)]))
def study():
 ns=[3329,3331,3333,3336,3339,3341,3342,3343,3344,3346,3347,3348,3349,3350,3351,3352,3353,3354,3356,3358,3361,3363,3365,3366,3367,3368,3369,3371,3372,3373,3374,3375,3376,3377,3378,3380,3382,3384,3386,3388,3390,3392,3393,3395,3397,3399]
 e=Easel(ns)
 compare(e,'command','back',(750,100,1250,400),[3333,3339,3346,3351,3356,3366,3374,3382,3399],340,stride=0)
 compare(e,'shadowturn','right',(1000,350,1400,700),[3333,3339,3341,3342,3343,3344,3346,3347,3348,3349,3351,3353,3354,3356,3358,3365,3377,3393],296,stride=0)
 compare(e,'sleeveb','cuff',(1100,500,1900,1150),[3333,3339,3341,3342,3343,3344,3346,3347,3348,3349,3351,3353,3356,3361,3368,3375,3382,3399],325,stride=100)
 compare(e,'southpaw','left',(200,550,850,1150),[3348,3352,3353,3354,3356,3361,3366,3369,3373,3377,3380,3384,3388,3392,3399],298,stride=100)
 compare(e,'heat','palm',(800,450,1150,900),[3333,3344,3354,3361,3365,3366,3368,3371,3373,3375,3377,3380,3384,3388,3392,3399],242,4,0)
 compare(e,'cordpath',None,(200,500,1800,1120),[3356,3361,3365,3366,3367,3368,3369,3371,3372,3373,3375,3377,3380,3382,3384,3386,3388,3390,3392,3395,3397,3399],610,2,100,.57)
if __name__=='__main__':study()
