"""The two border motifs have their own upward drift. Recover a common ink shape
in its moving coordinate system; modulate soft paper and dry points separately."""
from trace import *
from art import *
WIDTH,HEIGHT=317,888
START=99
def pull(n):
 # Vertical translation, including repeated scans.
 return -.381*(n-1412+sum(1 for k in HOLD if n<k<=1412)-sum(1 for k in HOLD if 1412<k<=n))
def acquire():
 # Single-channel pigment votes. Never copy the underlying illustration into these planes.
 art=load('clean.png',0)
 surface=[];stamps=[]
 x,y=np.meshgrid(np.arange(WIDTH),np.arange(H))
 for n,im in grab(SPAN):
  ref=warp(art,matrix(n,ORIGIN),(WIDTH,H)).astype(U)
  val=im[:,:WIDTH,1].astype(U)
  # The glint is behind the fine branch at the left. Remove its slow envelope
  # before measuring pressure. Use an analytic guess independent of shine.py.
  if n>=1416:
   t=n-1411-sum(1411<h<=n for h in HOLD)
   dx=x-510.+11.4*t;dy=y-574.-5.7*t
   light=.602*np.exp(-.5*(np.square((dx+dy*.524)/59.)+np.square(dy/101.)))
   ref+=(234.-ref)*light.astype(U)
  p=clip((val-ref-1.8)/np.maximum(249.-ref,49.))
  accepted=(y>=134)&(y<=945)&(x<312)
  b1=(x>89)&(y>=484)&(y<=508)&(n<1398)
  b2=(x>53)&(y>=518)&(y<=548)
  printband=(y>=428)&(y<=652)&(x>38)
  dark=(val+6<ref)|(val<90)
  accepted&=~(printband&dark)
  # Leave room for votes along a thin line through the lettering.
  accepted&=~((b1|b2)&(val>197.)&(cv.blur(val,(17,9))<200.))
  w=U([[1.,0.,0.],[0.,1.,START+pull(n)]])
  surface.append(warp(u8(p*255),w,(WIDTH,HEIGHT),True))
  stamps.append(warp(accepted.astype('uint8'),w,(WIDTH,HEIGHT),True,cv.INTER_NEAREST))
 return np.asarray(surface),np.asarray(stamps)
def vote(a,k):
 # Quantiles are selected only among accepted exposures.
 plate=np.zeros((4,HEIGHT,WIDTH),U)
 for y in range(0,HEIGHT,32):
  rr=np.s_[:,y:y+32]
  field=np.where(k[rr]>0,a[rr],255)
  counts=k[rr].sum(axis=0,dtype=np.int32)
  ranked=np.sort(field,axis=0)
  for j,q in enumerate([.25,.5,.76,.94]):
   idx=np.maximum(0,np.floor((counts-1)*q)).astype('int32')
   v=np.take_along_axis(ranked,idx[None],axis=0)[0]
   plate[j,y:y+32]=v.astype(U)/255.*(counts>0)
 lo,mid,hi,peak=plate
 # Select the continuous branch shapes. Disconnected powder specks are drawn later.
 m=mid*.78+hi*.22
 count,ids,cc,_=cv.connectedComponentsWithStats((blur(m,1.4)>.12).astype('uint8'))
 ok=cc[:,4]>92;ok[0]=False
 gate=blur(cv.dilate((ok[ids]).astype(U),None,iterations=4),1.25)
 art=clip((m-.028)*1.085)*gate
 halo=clip(peak*.82+hi*.3)*gate
 return art,halo,gate
def generate(plan):
 a,k=acquire()
 m,peak,gate=vote(a,k)
 k=U(k)
 dump('twig_master',np.hstack([u8(x*255) for x in (m,peak,gate)]))
 dates=[n for n in SPAN if n not in HOLD]
 x,y=np.meshgrid(np.arange(WIDTH,dtype=U),np.arange(HEIGHT,dtype=U))
 v=blur(m,.8)
 widths=blur(k.mean(axis=0),1.35)
 rng=np.random.default_rng(60)
 flicker=dotfield(rng,(WIDTH,HEIGHT),5)
 for i in range(0,len(dates),2):
  n=dates[i];last=dates[i+2]-1 if i+2<len(dates) else 1476
  win=np.s_[max(0,n-1327-1):min(len(SPAN),last-1327+2)]
  obs=U(a[win])/255.
  q=np.sum(obs*k[win],axis=0)/np.maximum(1.,k[win].sum(axis=0))
  confidence=blur((k[win].mean(axis=0)>.58).astype(U),1.4)
  # Follow areas of rapidly changing texture, at the scale of short lengths of brushwork.
  h=blur(np.abs(q-blur(q,1.2)),4.1)
  wet=blur(q,2.2)
  sparkle=fade(h,.043,.112)*confidence*gate
  sparkle=np.maximum(sparkle,fade(wet,.76,.945)*confidence*gate)
  sparkle*=fade(wet,.12,.36)
  local=blur(q,.95)*gate
  bed=m+confidence*.96*np.clip(local-v,-.56,.56)
  crispline=clip(bed+.124*(peak-bed)*sparkle)
  # Diagonal, partly broken print lattice with a separate registration for every pose.
  shiftx=rng.normal(0,.48);shifty=rng.normal(0,.55)
  grid=(np.sin((x+y)*1.54+shiftx+flicker*.39)+np.cos((x-y)*1.56+shifty))*.271
  noise=rng.random(m.shape,dtype=U)
  dot=fade(crispline+grid-noise*1.03,-.036,.036)
  alpha=clip(crispline+sparkle*.99*(dot-crispline))*gate
  alpha*=fade(x,314,286)
  alpha=clip(alpha*1.039)
  # Keep only narrow pressure tracks. Haze that sweeps over the edge is handled with the optics.
  col=np.array([213.,227.,242.],U)+sparkle[:,:,None]*U([38.,26.,13.])
  col=col+(U([249.,251.,255.])-col)*fade(alpha,.78,.96)[:,:,None]
  s,cx,cy=registration()[n]
  xx=(1913.-x-cx)/s+960.
  yy=(y+START+pull(n)-cy)/s+490.
  ribbon=np.interp(xx,[1511,1565,1625,1685,1745,1805,1865,1945,2016],
                     [755,682,645,598,568,546,538,534,540])
  band=fade(abs(yy-ribbon),52.,17.)*fade(xx,1606.,1675.)
  right=U([241.,246.,250.])+band[:,:,None]*U([-18.,-4.,4.])
  right_a=alpha*(.63+.35*band)
  for j in range(2):
   name='P%02d_%s_%04d'%(20+j,['LeftVine','RightVine'][j],n)
   leaf=paint(col,alpha) if not j else paint(right,right_a)
   if j:leaf=leaf[:,::-1]
   file=save(name,leaf)
   xx=0. if j==0 else W-WIDTH-6.
   yy=START+(.45 if j else 0.)
   plan.place(name,file,15.1+.1*j,[key(t,xx,yy+pull(t),a=.965 if j else 1.) for t in span(n,last)])
if __name__=='__main__':
 p=Plan();generate(p);p.finish('screen')
