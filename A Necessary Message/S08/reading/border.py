"""Separate aperture and dim reflected light above and below the active field."""
from palette import *
A=D/'border'
def paint():
 st=stack(A)
 st.still('BlackNorth',np.full((132,1920,3),8,'uint8'),420,FIRST,LAST,0,0)
 st.still('BlackSouth',np.full((132,1920,3),8,'uint8'),421,FIRST,LAST,0,948)
 groups=[[],[]]
 for n,ref in grab(range(FIRST,LAST+1),False):
  if hold(n)!=n:continue
  for side,strip in enumerate([ref[42:132],ref[948:1038]]):
   # Downsample along the film gate only. The last few pixels next to the
   # aperture change much faster in the vertical direction.
   p=c.resize(strip,(48,90),interpolation=c.INTER_AREA)
   seq=groups[side]
   if seq:
    last,prev=seq[-1]
    d=c.absdiff(prev,p)
    peak=d.max(axis=2)
    if n-last<10 and d.mean()<.69 and np.percentile(peak,99)<5 and n not in [3062,3067,3068,3075,3083,3143,3144,3147,3151,3164,3175,3178,3185,3268,3282]:continue
   seq.append((n,p))
 for side,seq in enumerate(groups):
  for i,(n,colour) in enumerate(seq):
   end=seq[i+1][0]-1 if i+1<len(seq) else LAST
   value=c.resize(colour,(1920,90),interpolation=c.INTER_CUBIC)
   # Extract only the soft reflected colour. The two black strips remain
   # separately editable in case a new aperture is needed.
   dist=np.max(c.absdiff(value,np.full_like(value,8)),axis=2)
   alpha=unit(dist.astype('float32')/28.)
   alpha[dist<2]=0.
   img=cut(alpha,value,np.full_like(value,8))
   st.still(('NorthGlow_' if side==0 else 'SouthGlow_')+str(n),img,422+side,n,end,0,42 if side==0 else 948)
  print(side,len(seq),flush=True)
 st.dump()
if __name__=='__main__':paint()
