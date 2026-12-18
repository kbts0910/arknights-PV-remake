"""The gate changes from pure black to warm reflected light at frame 3999."""
from palette import *
A=D/'aperture'
BLACK=3999
WHITE=4114
def paint():
 st=stack(A,FIRST,WHITE)
 for n,last,v in [(FIRST,BLACK-1,0),(BLACK,WHITE,8)]:
  for edge,label in [(0,'Top'),(948,'Foot')]:
   st.still('Gate'+label+'_'+str(n),np.full((132,1920,3),v,'uint8'),300,n,last,0,edge)
 groups=[[],[]]
 for n,b in grab(range(FIRST,WHITE+1),False):
  if hold(n)!=n:continue
  for j,part in enumerate((b[:132],b[948:])):
   val=c.resize(part,(144 if n==WHITE else 72,132),interpolation=c.INTER_AREA)
   seq=groups[j]
   if seq and n not in [FIRST,BLACK,4008,4017,4018,4080,4081,4087,4088,4112,4113,4114]:
    old,p=seq[-1]
    d=c.absdiff(val,p)
    if n-old<12 and d.mean()<.57 and np.percentile(d,99.5)<5.5:continue
   seq.append((n,val))
 for j,seq in enumerate(groups):
  for k,(n,p) in enumerate(seq):
   end=seq[k+1][0]-1 if k+1<len(seq) else WHITE
   base=0 if n<BLACK else 8
   value=c.resize(p,(1920,132),interpolation=c.INTER_CUBIC)
   edge=np.max(c.absdiff(value,np.full_like(value,base)),axis=2)
   a=unit(edge.astype('float32')/35.)
   a[edge<=1]=0.
   img=cut(a,value,np.full_like(value,base))
   l,t,r,b=bbox(img[:,:,3],1)
   if l>=r or t>=b:continue
   st.still(('GateUpperGlow_' if not j else 'GateLowerGlow_')+str(n),img[t:b,l:r],302+j,n,end,l,t+(948 if j else 0))
  print(j,len(seq),flush=True)
 st.dump()
if __name__=='__main__':paint()
