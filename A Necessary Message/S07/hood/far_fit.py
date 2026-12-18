"""Registration of cloud, horizon, nearest cairn and mid-distance flags."""
from palette import *
PATCH={
 'glow':(220,49,446,184),
 'gap':(931,83,270,114),
 'ridge':(389,352,466,77),
 'crossA':(5,367,57,94),
 'crossB':(395,375,92,100),
 'crossC':(741,388,60,119),
 'crossD':(1294,401,78,167),
 'mast':(1016,264,125,233),
 'foam':(192,515,495,74),
 'drift':(185,618,254,98),
 'branch':(477,457,150,53),
 'tall':(1472,0,176,433),
 'foot':(190,381,89,69)}
def maxmatch(ref,im,p,n):
 x,y,w,h=p
 speed=53 if x>=1440 else 20
 margin=245 if x>=1440 else 42
 x0=max(0,x-margin);x1=min(1920,x+w+margin)
 y0=max(0,y-21);y1=min(816,y+h+21)
 score=c.matchTemplate(im[y0:y1,x0:x1],ref[y:y+h,x:x+w],c.TM_CCOEFF_NORMED)
 i,j=np.unravel_index(np.argmax(score),score.shape)
 def peak(v):
  a,b,d=v
  return .5*(a-d)/(a-2*b+d) if abs(a-2*b+d)>.000001 else 0.
 dx=peak(score[i,j-1:j+2]) if j>0 and j<score.shape[1]-1 else 0.
 dy=peak(score[i-1:i+2,j]) if i>0 and i<score.shape[0]-1 else 0.
 return score[i,j],j+dx+x0-x,i+dy+y0-y

def registration():
 ref=frame(2625)[:,:,1].astype('float32')
 out=[]
 for n,b in active(range(FAR,CORD)):
  g=b[:,:,1].astype('float32')
  sigma=np.interp(n,[2599,2602,2604,2607,2611,2616,2620],[10,6,4,2,1.3,.8,.65])
  cur=blur(g,.65)
  std=blur(ref,sigma)
  vals=[]
  for name,p in PATCH.items():vals.extend(maxmatch(std,cur,p,n))
  probe=[]
  for x,y,w,h in [(40,91,150,158),(339,201,200,109),(906,106,279,116),(1119,122,215,129),(1307,249,230,152),(1577,50,120,240),(1035,565,356,177),(296,577,236,89),(9,596,145,77)]:
   probe.extend(np.round(b[y:y+h,x:x+w].mean((0,1)),2))
  out.append([n,*vals,*probe])
  if n<=2615 or n%7==0:
   print(n,' '.join('%s %.2f %.1f %.1f'%(k,*g) for k,g in zip(PATCH,np.reshape(vals,(-1,3)))),flush=True)
 np.savetxt(R/'farfit.csv',out,delimiter=',',fmt='%.5f')
if __name__=='__main__':registration()
