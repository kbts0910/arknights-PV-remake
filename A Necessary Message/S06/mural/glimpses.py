"""Recover narrow drawing details passing between moving white letters or the top etching."""
from pigment import *
from stencil import direct,reg,gap
BOX=(190,151,1770,880)
def glimpses():
 k='Sight'
 pics=[];flags=[]
 for n,v in grab([q for q in VIEWS[k] if q>=2263]):
  m=backmap(n,k,BOX)
  q=cv.remap(v,m,None,cv.INTER_LINEAR)
  lo=q.min(axis=2)
  hi=q.max(axis=2)
  ch=hi-lo
  avoid=((lo>162)&(ch<13))|((lo>226)&(ch<19))
  avoid|=(m[:,:,1]<=134)|(m[:,:,1]>=945)|(m[:,:,0]<1)|(m[:,:,0]>=1919)
  blade=(abs(m[:,:,0]-960)<9.)&(m[:,:,1]>438)&(m[:,:,1]<857)
  avoid|=blade&(lo>159)&(ch<23)
  pics.append(q)
  flags.append(np.where(avoid,0,255).astype('uint8'))
 a,m=vote(k,pics,flags,1.)
 put(QA/'Sight_detail.png',a);put(QA/'Sight_details.png',m)
 dump('uncover',a)
if __name__=='__main__':glimpses()
