"""Animated atmospheric illumination, soft aperture and wind-blown ash."""
from pan_art import *
sys.path.insert(0,str(PROJECT))
from Studio.layers import Scene
A_LIGHT=[4328,4329,4330,4331,4333,4336,4338,4341,4344,4348,4353,4358,4363,4368,4372,4375]
DUST=[(78,237,17,16),(274,334,40,27),(385,255,31,15),(684,156,53,41)]
def drift(n):
 times=(4328,4330,4332,4334,4336,4339,4342,4344,4345,4348,4350,4355,4358,4360)
 dx=(0.,-1.7,-2.9,-6.5,-11.65,-14.25,-18.9,-20.2,-22.1,-29.2,-30.9,-33.4,-36.25,-40.3)
 dy=(0.,1.85,2.75,4.7,9.2,11.25,15.2,16.6,18.,23.5,25.25,28.4,31.4,34.)
 return move(np.interp(freeze(n),times,dx),np.interp(freeze(n),times,dy))
def ash(stage,plan):
 mask=np.zeros((stage.shape[0],stage.shape[1]),np.uint8)
 src=frame(4328)
 for i,(x,y,w,h) in enumerate(DUST):
  rect=(x-w,y-h,x+w,y+h)
  p=localize(src,local('A',4328),rect);l=U(gray(p))
  matte=fade(l,75,131)*clip((l-48.)/182.)
  if i==3:matte*=shape('M646 175 Q665 166 680 146 Q693 124 710 127 Q723 136 715 153 Q701 179 680 166Z',size=(2*w,2*h),where=(rect[0],rect[1]),feather=1.9)
  solid=paint((202.,222.,239.),matte)
  tag='A.Mote.'+str(i)
  outer=save(tag,solid)
  keys=[]
  for n in range(4328,4363):
   shift=chain(drift(n),move(*rect[:2]))
   k=affinekey(n,chain(local('A',n),shift))
   if k[1]+w*2<0:break
   keys.append(k)
   if n%2==0:
    a,b=np.rint(shift[:,2]).astype(int)
    np.maximum(mask[b:b+2*h,a:a+2*w],u8(matte*255.),mask[b:b+2*h,a:a+2*w])
  plan.place(tag,outer,5.68+i*.001,keys,role='ember')
  if i==3:cv.ellipse(mask,(682,158),(42,22),-30,0,360,224,-1,cv.LINE_AA)
 mask=cv.dilate(np.uint8(mask>2),None,iterations=3)
 stage=cv.inpaint(stage,mask,8.,cv.INPAINT_NS)
 return stage
def softpass(v,allow,ref,plate,m):
 # Compare normalised gradient magnitude to the stock. The blur field
 # is a coarse optical map so it cannot carry any of the writing.
 shape=(58,32)
 def slope(a):
  px=blur(U(gray(a)),1.05)
  x=cv.Sobel(px,cv.CV_32F,1,0)
  y=cv.Sobel(px,cv.CV_32F,0,1)
  return np.minimum(cv.magnitude(x,y),270.)
 src=slope(v);base=slope(ref)
 good=cv.erode(U(allow),None,iterations=3)
 wt=fade(base,12,42)*good
 div=blur(area(wt*base,shape),.83)
 top=blur(area(wt*src,shape),.83)
 # Fraction of the wide defocus kernel. Only positions where the
 # reference has strong line edges can support reliable blur estimates.
 k=fade((top+1.)/(div+1.),.92,.26)*fade(div,.5,3.)
 k=.88*blur(k,.45)
 h,w=plate.shape[:2];iw,ih=shape
 m0=chain(move(-.5,-.5),np.diag([iw/W,ih/H,1.]),move(.5,.5),m)
 weight=clip(warp(k,m0,(w,h),True,cv.INTER_CUBIC,cv.BORDER_REPLICATE))
 b=wave(plate,5.6/m[0,0])
 return u8(U(plate)+(U(b)-U(plate))*weight[:,:,None])
def near_light(art,n,v):
 m=local('A',n)
 ref=warp(art,m,SIZE)
 d=U(gray(v))-U(gray(ref))
 ok=(exclude_near(n)==0)
 # Drop possible titles even within soft-focus regions. Slow changes
 # to the chest come through the grid of coloured illumination.
 a=U(gray(v))
 extra=(d>-7.)&(a>68.)&((d<30.)|((a<198.)&(d<51.)))
 extra[:,1600:]=False
 extra[:,:360]&=(d[:,:360]<7.)
 extra[299:601,1250:1490]=False
 ok|=(cv.erode(np.uint8(extra),None,iterations=1)>0)
 art=adjust(art,'A',n,v,ok,cell=(70,40))
 return softpass(v,ok,ref,art,m)
def gleam(plan,n,stage,source):
 if n>4333:return
 rect=(1309,805,1764,1066)
 x,y=rectmap(rect)
 ref=stage[box(rect)]
 v=localize(source,local('A',n),rect)
 wt=fade(U(gray(v))-U(gray(ref)),2.,11.)
 # Narrow warm glint passing left-to-right over the dark ridge, two
 # colours in the glare: a thin red rim and a peach specular centre.
 bright=U(gray(ref))
 a=clip((U(gray(v))-bright)/np.maximum(238.-bright,16.))
 a*=wt*fade(((x-1490.)/200.)**2+((y-923.)/100.)**2,1.3,.5)
 alpha=blur(soft(a,4.5),2.)
 if alpha.max()>.016:
  tag='A.Ridge.Spark.%d'%n
  plan.place(tag,save(tag,paint([159.,212.,255.],alpha)),5.64,[affinekey(n,chain(local('A',n),move(*rect[:2])))],role='gleam')
def build():
 plan=Plan()
 art=ash(canvas_a().copy(),plan)
 parts0=diagnostic(PIECES_A,'A',art,'cuts_a')
 for n,v in grab(A_LIGHT):
  stage=near_light(art,n,v)
  commit(plan,'A',parts0,stage,n,A_LIGHT,4378)
  gleam(plan,n,stage,v)
  print(n,'pan',flush=True)
 plan.finish('sweep')
def proof():
 sc=Scene([D/'sweep.json'],0,H,0)
 frames=[4328,4330,4332,4334,4336,4338,4342,4353,4368,4375]
 out=[];arr=[]
 for n,v in grab(frames):
  a=sc.render(n)
  ok=exclude_near(n)==0
  err=cv.absdiff(a,v)
  d=err[ok]
  print(n,'unprinted',round(float(np.mean(d)),2),'median',np.median(d),'p95',np.percentile(d,95),flush=True)
  view=u8(U(err)*5.)
  view[~ok]//=4
  out.append(np.hstack([block(b,n,438) for b in [v,a,view]]))
  if n in (4328,4334,4353,4375):dump('under%d'%n,a)
 dump('proof_pan',np.vstack(out))
if __name__=='__main__':
 if len(sys.argv)==1:build()
 proof()
