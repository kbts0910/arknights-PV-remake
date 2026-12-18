"""Spot meter for the setting sun. Locate narrow flare and penumbra
before fitting the broad atmospheric gradients."""
from .forms import *
from .floor import top
def point(n,x,y,k=.064):return project(n,float(x),float(y),k)
def sr(n):return point(n,1152.32,409.13)
def beacon(n):return point(n,67.,404.,.106)
def front(n):
 x=np.arange(1920.)
 y=top('Snow',x)
 for _ in range(2):
  u,v=project(n,x,y,(y-py)/(TOE-py))
  x=x+(np.arange(1920.)-u)
  y=top('Snow',x)
 return v
def exposure(n):
 return float(np.interp(n,list(range(4895,4913)),[0.,.021,.066,.094,.139,.181,.222,.29,.324,.391,.46,.56,.65,.74,.824,.917,.989,1.]))
def framebase(n,sc):
 a=sc.render(n,lambda dst,o,p,k:o.get('mesh')=='valley' and play(dst,o,p,k))
 if n<4912:a=c.addWeighted(a,exposure(n),np.full_like(a,8),1.-exposure(n),0.)
 return a
def stack():
 return Scene([D/(k+'.json') for k in ['hills','snow','body','fibre']])
def lens(n,bg,bgr):
 residual=bgr.astype('float32')-bg
 lamp=sr(n);blaze=beacon(n)
 x0=int(lamp[0])
 if n<4918:
  rows=[]
  r=residual[:,x0-110:x0+110,2]
  for j in [4,33,86,156,310,488]:
   v=c.GaussianBlur(r[j:j+8],(5,5),1.).mean(0)
   pos=int(v.argmax())
   width=int((v>v.max()*.54).sum())
   rows.append((j,pos-110,round(v.max().item(),1),width))
  print('Pillar',n,round(lamp[1],1),rows,flush=True)
 if n>4909:
  x,y=np.rint(blaze).astype('int32')
  l=max(0,x-42);t=max(0,y-57)
  r=residual[t:y+57,l:x+42,2].copy()
  a=c.GaussianBlur(r,(13,13),3.2)
  v,u=np.unravel_index(np.argmax(a),a.shape)
  x1,y1=int(u+l),int(v+t)
  print('Signal',n,'exp',x,y,'actual',x1,y1,round(a.max().item(),1),round(np.std(a).item(),1),flush=True)
 if n in [4908,4911,4917,4930,4950,4968,4980,5001,5023,5049,5074,5094,5102,5113]:
  x0,y0=np.rint(lamp).astype('int32')
  w=front(n)
  grad=np.abs(np.diff(bgr[:,:,2].astype('float32'),axis=0))
  for left in [240,700,1000,1250,1650]:
   y=int(w[left])
   if y<10:continue
   q=grad[y-22:y+22,left-100:left+100].mean(1)
   print('Snow',n,left,y,'at',int(q.argmax())-22,'strength',round(q.max().item(),2),flush=True)
  if y0>=6:
   p=residual[max(0,y0-51):y0+58,x0-68:x0+68]
   g=c.GaussianBlur(p,(7,7),1.3)
   mark=fit(np.hstack([u8(114.+g*1.8),bgr[max(0,y0-51):y0+58,x0-68:x0+68]]),1.8)
   save(S/('disc_'+str(n)+'.jpg'),mark)
 if n in [4908,4911,4917,4930,4950,4968,4980,5001,5023,5049,5074,5094,5102,5113]:
  x,y=np.rint(blaze).astype('int32')
  left=0;right=150;t=max(0,y-101)
  patch=np.vstack([bgr[t:y+95,left:right],u8(90.+residual[t:y+95,left:right]*1.5)])
  save(S/('flare_'+str(n)+'.jpg'),patch)
 down=c.resize(residual,(588,250),interpolation=c.INTER_AREA)
 e=u8(np.clip(down*2.7,-124.,124.)+124.)
 c.putText(e,str(n),(8,23),0,.61,(22,25,42),1,c.LINE_AA)
 return e
def analyze():
 sc=stack();pairs=[]
 marks=[4896,4899,4901,4902,4903,4904,4905,4906,4907,4908,4909,4910,4911,4912,4913,4914,4915,4916,4917,4920,4923,4930,4937,4944,4950,4957,4968,4974,4980,4991,5001,5013,5023,5033,5049,5056,5066,5074,5084,5094,5102,5107,5110,5113]
 for n in marks:
  bg=framebase(n,sc)
  q=frame(n)
  pairs.append(lens(n,bg,q))
  if len(pairs)%8==0 or n==marks[-1]:
   save(S/f'lens_{n}.jpg',np.vstack([np.hstack(pairs[i:i+2]) for i in range(0,len(pairs),2)]))
   pairs=[]
if __name__=='__main__':analyze()
