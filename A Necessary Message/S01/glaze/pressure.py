"""Separate optical densities on the double-exposed boots and cloak.
F402..445. The colour system is a three-pigment watercolour palette.
The original performance is the guide for brush pressure, not a backdrop.
All saved tracks are independent drawings held on twos/threes/fours.
"""
from .angles import *
from .contours import *
import json
Y,X=np.mgrid[:560,:1920].astype('float32')
H,W=Y.shape
def blur(im,r):
 if r<=2:return c.GaussianBlur(im,(0,0),r)
 s=max(1,int(r/2))
 a=c.resize(im,(W//s,H//s),interpolation=c.INTER_AREA)
 return c.resize(c.GaussianBlur(a,(0,0),r/s),(W,H),interpolation=c.INTER_LINEAR)
def mask(p,r=5):
 m=np.zeros((H,W),np.float32)
 c.fillPoly(m,[np.int32(p)],1.)
 return blur(m,r)
def palette(f,t,s):
 # Values (ink tone, blue separation, red separation) in cool carbon ink.
 scale=np.float32([0,8,21,54,94,129,164,187,201,213,220,225,230,255])
 table=np.array([[5.,8.,8.8,8.2,8.4,8.4,7.8,5.3,3.2,1.3,.72,.6,.6,.6],
  [-.2,-4.5,-8.,-8.3,-7.6,-6.75,-5.2,-3.,-2.2,-.85,-.2,-.1,0.,0.]])
 if t>=421:
  table[0,1:8]+=[1,.8,1.7,1.9,1.3,.3,-.1]
  table[1,1:8]+=[.5,1.,1.,.34,.24,.13,.15]
 if t>=446:
  table[0,1:8]+=[1.8,.5,.84,-.93,-1.35,-.9,-.8]
  table[1,1:8]-=[-.6,.25,1.1,.7,.45,.1,0]
 lookup=np.float32([np.interp(np.arange(256),scale,row) for row in table])
 b,r=[c.LUT(u8(f),q) for q in lookup]
 # Rust is kept off laces and all the snow. A separate plate carries it.
 return c.merge((np.clip(f+b+s,0,255),f.copy(),np.clip(f+r-s*.5,0,255)))
def fabric():
 a=shot.asset('paper').astype('float32')
 b=c.copyMakeBorder(a,0,0,711,995,c.BORDER_REFLECT_101)
 b=b[:,:,1]
 rng=np.random.default_rng(816)
 noise=rng.standard_normal(b.shape,dtype='float32')
 g=229.0+(b-223.5)*.33+.7*noise
 return u8(c.merge((g+.65,g,g-.15)))
def rusty(t,im):
 if t<=424:return np.zeros((H,W),np.float32)
 x=np.interp(t,[427,431,434,437,443,446,452,456,459,462],[961,955,917,942,985,991,988,940,912,954])
 region=unit((119.-np.abs(X-x-.21*(Y-114)))/36)*unit((383.-Y)/75.)
 b,g,r=c.split(im.astype('float32'))
 return unit(blur((r-g+2.)/29.,1.5))*region*unit((210-g)/21.)
def pigment(t,paper):
 a=frame(t)
 g=a[:,:,1].astype('float32')
 # Recover optical pressure, with smooth bleed and a slight dry-edge bloom.
 # Cut the highest quantisation frequency, then add paper fibre.
 leaf=paper[:,:,1].astype('float32')
 sm=blur(g,.89)
 grain=(leaf-blur(leaf,1.5))
 f=unit((g*0.895+sm*.105+grain*.493)/255.)*255.
 f=np.minimum(leaf,f)
 colour=palette(f,t,.28*grain)
 return colour,rusty(t,a)
def crop(st,name,im,z,t,stop):
 y,x,w,h=0,0,0,0
 x,y,w,h=c.boundingRect((im[:,:,3]>2).astype('uint8'))
 if w==0 or h==0:return
 x0=max(0,x-3);y0=max(0,y-3)
 patch=im[y0:y+h+3,x0:x+w+3].copy()
 patch[patch[:,:,3]==0]=0
 st.still(name,patch,z,t,stop-1,x0,y0)
def paint(st,t,stop,background):
 offset=t*23%425
 paper=background[:,offset:offset+W].astype('float32')
 goal,rust=pigment(t,paper)
 g=goal[:,:,1]
 # Trace a soft ground tone under the figures using the nearest sky.
 # It can be exposed in the scene by hiding the leg or the flying arm.
 leg=mask(LEGS[t][0],7)
 back=mask(LEGS[t][1],8) if len(LEGS[t])>1 else leg*0
 fly=mask(FLY[t],6) if t in FLY else leg*0
 x0,y0,m=DART[t]
 seam=y0+np.where(X<x0,(x0-X)*.425,(X-x0)*m)
 arm=unit(.5+(seam-Y)/32.)
 shoulder=unit((X-1028-.23*Y)/62.)
 if t<415:shoulder*=0
 # Order angles and cross-over holds. Preserve a soft fill below the straps.
 leg_weight=unit(.20+(202.-g)/63.)
 foot=unit(np.maximum(leg,back))*leg_weight
 alt=unit(1-foot)
 under=blur(alt*g,62)/np.maximum(.0001,blur(alt,62))
 amount=unit(.21+(t-402)/51.)
 under=np.clip(under,216.-122*amount,224)
 clear=np.maximum(g,g+foot*(under-g))
 pigment_floor=np.minimum(.64*g,49.)
 density=unit((paper[:,:,1]-g)/np.maximum(1.,paper[:,:,1]-pigment_floor))
 # We divide the total optical depth into independent layers. Overlapping
 # opaque marks are reserved for the central boot, not the cloak.
 energy=np.minimum(11.,-np.log(np.maximum(1e-5,1-density)))
 pure=unit(1-np.log(np.maximum(clear,1.)/230.)/np.minimum(-.001,np.log(np.maximum(g,1.)/230.)))
 sole=unit(.68*pure+.32*foot)
 flick=fly*.67
 lace=unit((X-np.interp(t,[402,406,409,412,415,418,421,424,427,431,434,437,441,443],[1010,1406,1465,1297,1085,799,604,773,1132,1072,911,721,491,798]))/23.+.4)
 # Soft snow crystals dry first. Split the arm and its return fold below.
 sky=unit((g-160.)/58.)
 sky=np.maximum(sky*.69,unit((X-1260)/322))
 fields=[]
 left=np.ones((H,W),np.float32)
 def reserve(name,m):
  nonlocal left
  fields.append((name,left*m));left=left*(1-m)
 reserve('G08_FlyingInk',flick)
 reserve('G07_Heel',back*sole)
 reserve('G06_Straps',lace*sole)
 reserve('G05_Boot',unit(sole*(1-lace)/np.maximum(.001,1-lace*sole)))
 reserve('G01_Snow',sky)
 reserve('G04_Lining',shoulder)
 reserve('G03_Arm',arm)
 fields.append(('G02_Return',left))
 # Calibrate two pigments independently. Transmittance is multiplicative.
 # A constant colour for each ink deposit avoids white seams at overlaps.
 absorb=np.maximum(.001,1-np.exp(-energy))
 hue=np.clip(paper+(goal-paper)/absorb[:,:,None],0,255)
 # Record warm threading outside the blue-black plates. Chroma in very light
 # ink is low, so the blue pigment can be thin while the red stays saturated.
 for name,share in fields:
  alpha=unit(1.-np.exp(-energy*share))
  im=u8(np.dstack((hue,255.*alpha)))
  crop(st,f'{name}_{t}',im,20+int(name[2]),t,stop)
 if rust.max()>.05:
  red=goal.copy()
  red[:,:,2]=np.minimum(255.,g+34.)
  red[:,:,0]=np.maximum(0.,g-.5)
  crop(st,f'G09_Rust_{t}',u8(np.dstack((red,255.*rust))),29,t,stop)
PULSE={402:[404,405],409:[410],415:[417],421:[423],427:[430],434:[436]}
def breathe(st,t,stop):
 # Faint, changing off-white scumble and paper grit continue on some held
 # drawings. Sample only local change in pressure. Two separate exposures
 # let the viewer adjust the lifted highlights and the flecks of charcoal.
 times=PULSE.get(t,[])
 for n,e in zip(times,times[1:]+[stop]):
  ref=frame(t)[:,:,1].astype('float32')
  d=frame(n)[:,:,1].astype('float32')-ref
  rng=np.random.default_rng(12521+n)
  d=d*.7+blur(d,.72)*.27
  d*=1.+.096*rng.standard_normal(ref.shape,dtype='float32')
  for z,(label,val,signal) in enumerate([('Soot',15.,-d),('Blot',252.,d)]):
   wet=unit((signal-.6)/np.maximum(12.,np.abs(ref-val)))
   wet=np.minimum(wet,.55)
   im=np.empty((H,W,4),np.uint8)
   im[:,:,:3]=[val+3,val,val-3]
   im[:,:,3]=u8(wet*255)
   crop(st,f'G10_{label}_{n}',im,29.3+z*.1,n,e)
def main():
 st=Stack(T,402,445,256,(W,H))
 bg=fabric()
 save(T/'Rice.png',bg)
 for t,stop in zip(CUES,CUES[1:]):
  if t>=446:break
  st.still(f'G00_Rice_{t}',T/'Rice.png',20,t,stop-1,-(t*23%425),0)
  paint(st,t,stop,bg)
  breathe(st,t,stop)
  print(t,len(st.layers),flush=True)
 st.dump('layers.json')
if __name__=='__main__':main()
