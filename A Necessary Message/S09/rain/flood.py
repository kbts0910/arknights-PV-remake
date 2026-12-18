"""Letterpress exposures and the dissolving ink between the two gestures.
Only scalar masks are used here. The three captions use their own tracks.
"""
from punch import *
UP=360;DOWN=838;HGT=DOWN-UP
TINT=[65,76,229]
LIVE={'ONE':[(3305,3321)],'DROP':[(3313,3321)],'OF':[(3316,3321)],'RAIN':[(3319,3321)],
      'THE':[(3368,3388),(3392,3395)],'STORM':[(3379,3388),(3392,3395)]}
def aura(a,r):return cv.dilate(a,cv.getStructuringElement(cv.MORPH_ELLIPSE,(r*2+1,r*2+1))) if r else a
@lru_cache(None)
def typebar(code):
 a=punches()[code].copy()
 letters='O1 N1 E1 D R1 O2 P T1 H E2 O4 R3 M'.split()
 if code in letters:
  # White letters cross the red stems on the pair of baselines.
  # Retain the flared serifs and fit the shafts across their intersections.
  close=cv.morphologyEx(a,cv.MORPH_CLOSE,np.ones((9,1),np.uint8))
  a=np.maximum(a,close*.77)
  count,lab,stat,cent=cv.connectedComponentsWithStats(np.uint8(a>.067),8)
  a*=np.where(stat[:,4]<45,0.,1.)[lab]
  a=clip((a-.044)*1.05)
  inner=cv.erode(a,np.ones((3,3),np.uint8))
  a=a+.24*(inner-a)
 if code in ('S','T2','A','I','N2'):a=blur(a,.51)
 # Bevelled outlines bloom at the out-of-focus end of each stroke.
 l,r=PUNCHES[code];x,y=rectmap((l,ORIGIN_Y,r,HIGH))
 amount=.23+.62*fade(np.sin(x*.033+y*.021),-.11,.97)
 a=a+(blur(a,2.28)-a)*amount*.72
 return clip(a*.986)
def press(label):return np.hstack([typebar(k) for k in WORDS[label]])
def tracking(word,n):
 m=freeze(n);x,y,z=place_stamp(word,m,11)
 return float(x),float(y)
def live(plan):
 for i,(word,pairs) in enumerate(LIVE.items()):
  for j,(f0,f1) in enumerate(pairs):
   positions=[(n,*tracking(word,n)) for n in range(f0,f1+1)]
   for k,code in enumerate(WORDS[word]):
    l,r=PUNCHES[code];a=typebar(code)
    asset=save('Ruby_'+code,paint(TINT,a))
    path=[key(n,l+x,ORIGIN_Y+y) for n,x,y in positions]
    plan.place('Ruby.%s.%s.%d'%(word,code,j+1),asset,16.+.01*i+.001*k,path,role='capital',word=word)
  print(word,'electrotype',flush=True)
def positive(n,im,left,right):
 block=im[UP:DOWN,left:right]
 b,g,r=[k.astype(U) for k in cv.split(block)]
 x,y=rectmap((left,UP,right,DOWN))
 v=r-.6*g-.4*b
 a=clip(.57*((r-11.)/218.)+.43*((v-2.1)/155.))
 a*=fade(v,4.,34.)*fade(g,208.,105.)
 # Improve the transition into the bright edge on the newly illuminated wrist.
 # The hand has a much lower green-to-blue ratio than the ink.
 cool=fade(g-b,-8.,8.)
 light=fade(g,42.,74.)*fade(r,144.,220.)*fade(g,129.,85.)*fade(b,122.,73.)
 dark=fade(g,19.,69.)*fade(r,63.,213.)*fade(v,64.,146.)
 on_hand=np.maximum(light*.92,dark*.63)*(.40+.60*cool)
 if 3297<=n<=3301:a*=fade(x,494.,461.)
 if 3302<=n<=3303:a*=1.-fade(x,547.,591.)*fade(x,812.,702.)*fade(y,544.,610.)
 if 3357<=n<=3358:a*=fade(x,568.,532.)
 if n==3368:
  # The first single T crosses the palm on its dark side. Restore the complete shaft.
  tt=warp(typebar('T2'),move(893-left,ORIGIN_Y-UP),(right-left,HGT))
  a=np.maximum(tt,a*fade(x,1855.,1870.))
 if n>3356 and n!=3368:
  # Finger and ribbon highlights can run through the thin openings in S and O.
  focus=fade(x,579.,601.)*fade(x,1482.,1434.)
  if n>=3399:focus=np.maximum(focus,fade(x,1454.,1490.)*fade(x,1737.,1648.)*fade(y,661.,688.))
  if 3368<=n<=3373:
   lo={3368:817,3369:911,3371:906,3372:920,3373:1153}[n]
   on_hand*=fade(x,lo-7.,lo+2.)
  if 3374<=n<=3378:on_hand*=fade(x,1111.,1124.)
  if n>=3389:
   on_hand*=fade(x,1097.,1116.)
  if n>=3369:
   bias=fade(g-b,-4.,6.)
   neutral=fade(np.abs(g-b),32.,8.)
   vivid=fade(r,112.,206.)*fade(g,124.,84.)*fade(b,112.,76.)
   inky=clip((.26+.80*bias)*neutral*vivid)
   on_hand=clip(.64*on_hand+.46*inky*fade(on_hand,.03,.52))
   if n>=3373:
    on_hand*=.22+.78*fade(g-b,-7.,4.)
    on_hand=np.maximum(on_hand,a*fade(x,1200.,1245.)*fade(x,1397.,1333.)*fade(g,183.,111.))
  a+=(on_hand-a)*focus
 # Clip the variable-length echo to the guide marks on the chase.
 if n<3389:low,hi=426.,655.
 elif n<=3391:low,hi=403.,663.
 elif n<3398:low,hi=401.,668.
 elif n==3398:low,hi=401.,713.
 else:low,hi=416.,780.
 a*=fade(y,low-5.,low)*fade(y,hi+7.,hi)
 # Cover the narrow rows hidden by the two independent white lines.
 label=white_ink(n,(left,UP,right,DOWN))
 obscure=np.uint8(label>.151)
 if obscure.any():
  ref=cv.inpaint(u8(a*255.),obscure,3.1,cv.INPAINT_NS).astype(U)/255.
  a+=fade(label,.15,.39)*(ref-a)
 return clip((a-.019)*1.037)
def echo_ranges(n):
 if 3286<=n<=3301:return [('ONE',0,721)]
 if 3302<=n<=3304:return [('ONE_DROP',0,1710)]
 if 3305<=n<=3306:return [('DROP',488,1300)]
 if 3307<=n<=3309:return [('DROP',480,1138),('OF',1138,1465)]
 if 3310<=n<=3312:return [('DROP_OF',480,1611)]
 if n==3313:return [('OF',1066,1640),('RAIN',1640,1920)]
 if 3314<=n<=3315:return [('OF_RAIN',1102,1920)]
 if 3316<=n<=3318:return [('RAIN',1440,1920)]
 if 3357<=n<=3367:return [('THE',13,800 if n<3363 else 596)]
 if 3368<=n<=3378:return [('STORM',749 if n<=3373 else 1070,1920)]
 if n in (3389,3390,3391,3396,3397,3398,3399):return [('THE',64,592),('STORM',1085,1872)]
 return []
def stage(n):return n+int(n+1 in HOLD)
def float_echo(plan,start,end):
 for n,im in grab([k for k in samples(range(start,end+1)) if echo_ranges(k)]):
  for label,l,r in echo_ranges(n):
   a=positive(n,im,l,r)
   if a.max()<.05:continue
   s='Echo_%s_%04d'%(label,n)
   plan.expose(s,save(s,paint(TINT,a)),16.2,n,stage(n),l,UP,word=label,role='kinetic')
  if n%7==0:print(n,'kinetic',flush=True)
def dust_level(n):
 return float(np.interp(n,[3322,3323,3325,3327,3329,3330,3333,3335,3338,3340,3342,3343,3346,3348],
                            [.934,.897,.768,.637,.516,.421,.257,.168,.093,.039,.012,.008,.003,.0]))
def shatter(n,word):
 l,r=interval(word);rng=np.random.default_rng(610702+n*8+list(WORDS).index(word))
 base=press(word);x,y=rectmap((l,ORIGIN_Y,r,HIGH))
 fraction=dust_level(n)
 rise=clip((n-3321)/13)
 offset=np.interp(n,[3322,3326,3330,3336,3341],[0.,.7,.9,1.,1.4])
 dx={'ONE':-.2,'RAIN':2.45,'DROP':.4,'OF':.44}[word]*offset
 # The splinter speed increases as the broad red stems disappear.
 dx+=rise*1.3*dotfield(rng,(r-l,HEIGHT),(11,20))
 dy=-rise*.55+rise*1.70*dotfield(rng,(r-l,HEIGHT),(11,17))
 plate=cv.remap(base,x-l-dx,y-ORIGIN_Y-dy,cv.INTER_LINEAR)
 outline=clip((plate-.033)*1.09)
 raw=band(n)[:,l:r].astype(U)/255.
 if n>=3327:
  raw*=fade(y,429.,435.)*fade(y,656.,650.)
 # Screen grain has a broad, pulsing envelope and sharp scatter inside each cell.
 t=rng.random(size=base.shape,dtype=U)
 t+=.112*dotfield(rng,(r-l,HEIGHT),4.)+.079*dotfield(rng,(r-l,HEIGHT),(20.,25.))
 t=np.mod(t,1.)
 keep=np.float32(t<fraction)
 simulated=(keep*.81+fraction*.19)*outline
 simulated=.68*blur(simulated,.43)+.32*blur(simulated,1.1)
 removed=white_ink(n,(l,ORIGIN_Y,r,HIGH))
 cover=fade(removed,.04,.26)
 if n>=3324:
  cover=np.maximum(cover,fade(x,788.,833.)*fade(x,1420.,1360.)*fade(n,3324.,3327.))
 visibility=blur(np.float32(aura(base,9)>.03),2.)
 a=raw*visibility
 if n>=3335:a*=fade(a,.009,.059)
 return clip(a+(simulated-a)*cover)
def dust(plan):
 for n in samples(range(3322,3348)):
  for word in list(WORDS)[:4]:
   a=shatter(n,word)
   if a.max()<.014:continue
   s='Dust_%s_%04d'%(word,n)
   plan.expose(s,save(s,paint(TINT,a)),16.3,n,stage(n),interval(word)[0],ORIGIN_Y,word=word,role='dust')
  if n%6==0:print(n,'grain',flush=True)
def main(task):
 plan=Plan()
 if task=='live':live(plan)
 if task=='echo1':float_echo(plan,3286,3318)
 if task=='echo2':float_echo(plan,3357,3399)
 if task=='dust':dust(plan)
 plan.finish(task)
if __name__=='__main__':main(sys.argv[1])
