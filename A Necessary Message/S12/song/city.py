"""Register the courtyard and the portrait in their common world.

Disjoint parts of the old, near and wide camera negatives are selected in
material coordinates. Do not use the orange print, dark halftone figures,
white titles, seal or sword to paint the unlettered picture.
"""
from prime import *
from pigment import band,window,wh
B_NEG=[4379,4380,4382,4384,4387,4390,4394,4398,4402,4406,4410,4413,4415,4416]
C_NEG=[4422,4424,4426,4428,4431,4433,4436,4439,4442,4445,4450,4454,4458,4463,4467,4469,4470,4472,4474,4478,4483,4488,4491,4496,4498,4502,4507,4511,4513,4514,4515,4516,4518,4519,4520]
def city_source(q,n):
 m=local(q,n)
 x,y,r,b=left(q,n)
 rect=(max(0,int(x)),max(0,int(y)),min(CITY_SIZE[0],int(r)+1),min(CITY_SIZE[1],int(b)+1))
 return m,rect
@lru_cache(None)
def screen():
 return rectmap((0,0,W,H))
def remove_white(n,v,hard=True):
 x,y=screen()
 avoid=((x<495)&(y>18)&(y<1049))|((x<520)&(y>274)&(y<912))
 if n==4416:avoid|=(x<526)
 if n<4379:avoid|=((x<499)&(y>3)&(y<1075))
 avoid|=(y>495)&(y<578)&(x>1460)
 avoid|=((y>511)&(y<557)&(x>1078))
 avoid|=(x>1158)&(x<1386)&(y>467)&(y<599)
 if n==4416:avoid|=(x>1000)&(y>453)&(y<630)
 return avoid
def portrait():
 w,h=CITY_SIZE
 total=np.zeros((h,w,3),U);cnt=np.zeros((h,w),U)
 aperture=edge_ramp()
 for n,src in grab(B_NEG):
  avoid=remove_white(n,src)
  good=np.uint8(~avoid)
  wt=U(good)*(.007+.993*fade(cv.distanceTransform(good,cv.DIST_L2,3),0.,39.))*aperture
  if n<4381:wt*=.8
  if n>=4413:wt*={4413:.7,4415:.24,4416:.062}[n]
  m,rect=city_source('B',n);k=box(rect)
  mat=localize(src,m,rect)
  alpha=localize(wt,m,rect,cv.INTER_LINEAR)
  total[k]+=U(mat)*alpha[:,:,None]
  cnt[k]+=alpha
  if n%2==0:print(n,'uncover',flush=True)
 ref=u8(total/np.maximum(cnt[:,:,None],1.e-7))
 put(QA/'city_portrait.png',ref)
 put(QA/'city_p_known.png',u8(255.*clip(np.sqrt(cnt/.45))))
 dump('portrait',ref)
 grid(ref[:1265,1120:2770],'portrait_grid',(1120,0,2770,1265),100,1500)
def margins(n):
 # Screen boundaries of the independently timed black ornaments. On
 # the first shot they fit entirely within the torso and lamp area.
 x,y=screen()
 right=(x>1160)&(x<1755)&(y>110)&(y<1050)
 left=(x>167)&(x<718)&(y>115)&(y<1050)
 spike=(n>=4498)&(x>737)&(x<1185)&(y>0)
 return right|left|spike
def orange(n,v,pad=3):
 b,g,r=cv.split(v)
 shift=cv.subtract(r,b);red=cv.subtract(r,g);warm=cv.subtract(g,b)
 above=(shift>79)&(r>173)&(red>43)&(warm>13)
 # Exclude the central fiery typeset, its broken edges and the orange
 # flash in the PUBLISH slash. The skyline and red sash are unrestricted.
 x,y=screen()
 zone=(y>211)&(y<878)&(x>9)&(x<1904)
 if n<4470:zone&=(y<864)&(y>200)
 if n<4441:zone&=(y<498)
 return cv.dilate(np.uint8(zone&above),None,iterations=pad)>0
def collect(candidates,filename):
 w,h=CITY_SIZE
 total=np.zeros((h,w,3),U);cnt=np.zeros((h,w),U)
 picked=np.zeros((h,w,3),np.uint8);peak=np.zeros((h,w),np.uint8)
 strict=np.zeros((h,w),U)
 x,y=screen()
 for n,v in grab(candidates):
  m,rect=city_source('C',n)
  k=box(rect)
  # Retain the sharpest colour at the bottom. Later exposures have a
  # stronger linear flare, so they serve as extensions only.
  flare=max(0.,(n-4498)/22.)
  mask=orange(n,v)
  wings=margins(n)
  good=~mask
  w0=U(good)*(.03+.97*fade(cv.distanceTransform(np.uint8(good),cv.DIST_L2,3),0.,19.))
  edge=fade(np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y)),1.,57.)
  avail=(.006+.994*edge)*w0
  if n<4424:avail*=.4
  if n>4498:avail*=(1.-.985*fade(float(n),4498.,4518.))
  if n>4441 and n<4470:avail*=.78
  # Black stipple is a subtractive pass. Within its reach, select the
  # upper colour envelope. Elsewhere use a weighted negative average.
  clear=localize(v,m,rect)
  certainty=localize(avail,m,rect,cv.INTER_LINEAR)
  unsure=localize(np.uint8(wings),m,rect,cv.INTER_NEAREST)>0
  valid=localize(np.uint8(good),m,rect,cv.INTER_NEAREST)>0
  y0=gray(clear)
  choose=(y0>peak[k])&valid
  picked[k][choose]=clear[choose]
  peak[k][choose]=y0[choose]
  certainty*=np.where(unsure,.24,1.)
  strict[k]+=certainty*(~unsure)
  total[k]+=U(clear)*certainty[:,:,None]
  cnt[k]+=certainty
  if n%3==0:print(n,'courtyard',flush=True)
 avg=u8(total/np.maximum(cnt[:,:,None],1.e-7))
 put(QA/(filename+'_avg.png'),avg)
 put(QA/(filename+'_peak.png'),picked)
 put(QA/(filename+'_trust.png'),u8(255.*clip(np.sqrt(strict/1.2))))
 put(QA/(filename+'_count.png'),u8(255.*clip(np.sqrt(cnt/.3))))
 dump(filename+'_peak',picked)
 dump(filename+'_avg',avg)
def pair(basename):
 avg=load(basename+'_avg.png')
 peak=load(basename+'_peak.png')
 known=U(load(basename+'_count.png'))/255.
 trust=U(load(basename+'_trust.png'))/255.
 # Sharp halftone dots get stronger rejection than soft bright paper.
 delta=np.maximum(U(gray(peak))-U(gray(avg)),0.)
 k=fade(delta,1.5,19.)
 k=np.maximum(k,blur(k,.91))
 k*=.98-.89*fade(trust,.0,.88)
 out=u8(U(avg)+(U(peak)-U(avg))*k[:,:,None])
 return out,known
def insert(under,ink,keep):
 return u8(U(under)+(U(ink)-U(under))*clip(keep[:,:,None]))
def enrich(base,reference,known,cell=(95,61),range0=12.):
 z=U(base);delta=U(reference)-z
 magnitude=U(np.mean(np.abs(delta),axis=2))
 wt=known/(1.+(magnitude/35.)**2)
 coarse=blur(area(delta*wt[:,:,None],cell),1.52)
 density=blur(area(wt,cell),1.52)
 change=np.clip(coarse/(density+.002)[:,:,None],-range0,range0)
 return u8(z+up(change,base.shape[1::-1]))
def softedge(valid,radius,initial=.05):
 gap=cv.distanceTransform(np.uint8(valid),cv.DIST_L2,3)
 return U(valid)*(initial+(1.-initial)*fade(gap,.0,radius))
def stitch():
 w,h=CITY_SIZE
 a0,w0=pair('court')
 a1,w1=pair('below')
 bottom=insert(a1,a0,softedge(w0>.001,46.,.07)+(w1==0))
 guide,mask=paint_guide('C',(0,0,w,h))
 g=(mask>191)
 p=load('city_portrait.png')
 k=load('city_p_known.png')
 okp=(k>0)
 # Clean portrait centre and lamp use the nearer exposure. The other
 # actor and buildings come from the earlier, unobstructed courtyard.
 x,y=rectmap((0,0,w,h))
 left=g&(x<1913)&(y>30)&(x>21)
 same=okp&left
 # Match the shared edges with a low-frequency correction, independent
 # of the animated field used to light the live shot.
 guide=enrich(guide,bottom,U(left&(w0>.03)),(52,37),19.)
 p=enrich(p,guide,U(same),(25,16),8.)
 def mix_first(base,add,ok,known,dist):
  r=softedge(ok,dist,.12)
  k=blur(softedge(known,22,.0),1.4)
  return insert(base,add,np.maximum(r,U(ok)*(1.-k)))
 known=(w0+w1)>.0
 raw=mix_first(bottom,p,okp,known,31.)
 known|=okp
 raw=mix_first(raw,guide,left,known,52.)
 known|=left
 fill=nearest(raw,known)
 # Fill gaps at the upper paper edge, slit reflections and offstage
 # margins. Do not diffuse the visible grain inside the portrait.
 edge=(~known)&(cv.dilate(np.uint8(known),None,iterations=11)>0)
 fill=cv.inpaint(fill,np.uint8(edge),5.,cv.INPAINT_NS)
 far=1.-soft(U(known),7.)
 fill=insert(fill,soft(fill,23.),clip(far))
 put(QA/'city_work.png',fill)
 put(QA/'city_valid.png',np.uint8(known)*255)
 dump('city_raw',fill)
 grid(fill,'city_grid',(0,0,w,h),100,1940)
 grid(fill[:1250,1540:2780],'city_right',(1540,0,2780,1250),100,1130)
 grid(fill[1060:,:],'city_feet',(0,1060,w,h),100,1930)
 grid(fill[:1290,0:1710],'city_left',(0,0,1710,1290),100,1380)
 print('covered',round(float(known.mean()),5))
if __name__=='__main__':
 action=sys.argv[1]
 if action=='portrait':portrait()
 elif action=='court':collect([n for n in C_NEG if n<=4496],'court')
 elif action=='below':collect([n for n in C_NEG if n>=4498],'below')
 elif action=='stitch':stitch()
