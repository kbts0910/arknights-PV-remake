"""Join the drawing under the four moving crops. Areas with unseen paper receive a new wash."""
from atlas import *
from mesh import backmap
from glimpses import BOX
def soft(a,s):
 h,w=a.shape[:2]
 if s<4:return blur(a,s)
 div=max(1,round(s/2.))
 return up(blur(area(a,(max(3,w//div),max(3,h//div))),s/div),(w,h))
def hilt():
 k='Hilt';a,counts=raw(k)
 # At maximum speed this tip passes behind the small type for one exposure only.
 p=(1860,368,2800,666);rc=region(k,*p)
 u=backmap(2204,k,p)
 direct=cv.remap(frame(2204),u,None,cv.INTER_LINEAR)
 x,y=coords(k,p)
 risk=fade(x,2040.,2264.)*fade(y,432.,493.)*fade(y,624.,577.)
 lo=direct.min(axis=2)
 mask=(lo>163)&(direct.max(axis=2)-lo<24)&(u[:,:,1]>468)&(u[:,:,1]<601)
 mask|=(u[:,:,0]>1916)
 hidden=cv.dilate(np.uint8(mask),None,iterations=3)>0
 fixed=bridge(direct,hidden,4,36.)
 a[rc]=mix(a[rc],fixed,risk)
 # Remove the remaining white dust from the first slash where a highlight crosses the hair.
 rc=region(k,1740,401,2340,614)
 q=a[rc].copy()
 hole=(q.min(axis=2)>175)&(q.max(axis=2)-q.min(axis=2)<25)
 a[rc]=bridge(q,cv.dilate(np.uint8(hole),None,iterations=3)>0,3)
 publish(k,retina(a,.42))
def silk():
 k='Silk';a,num=raw(k)
 p=(-540,390,35,860);rc=region(k,*p);x,y=coords(k,p)
 sub=a[rc].copy()
 dirt=(sub[:,:,1]>88)&(x<-166)&(y>418)
 ok=bridge(sub,cv.dilate(np.uint8(dirt),None,iterations=5)>0,4,22.)
 # New dark cloth follows the edge where the pale ornamental line was never unobstructed.
 f=fade(x,2.,-140.)*fade(y,408.,483.)*fade(y,843.,765.)
 noise=dotfield(np.random.default_rng(42),(575,470),23)*1.9
 washed=soft(np.minimum(ok,76),10.)
 washed[:,0:49]=washed[:,49:50]
 a[rc]=mix(sub,u8(washed+noise[:,:,None]),f*.93)
 p=(2001,145,2410,337);rc=region(k,*p)
 sub=a[rc].copy()
 lo=np.min(sub,axis=2)
 mask=(lo>181)&(np.max(sub,axis=2)-lo<27)
 v=bridge(sub,cv.dilate(np.uint8(mask),None,iterations=3)>0)
 a[rc]=v
 publish(k,retina(a,.295))
def sight():
 k='Sight';a,num=raw(k)
 # Under the thin caption use the phase in the gaps between the moving letters.
 p=BOX;rc=region(k,*p);x,y=coords(k,p)
 detail=load('Sight_detail.png')
 votes=load('Sight_details.png',0)
 q=a[rc].copy()
 face=fade(x,480,585)*fade(x,1410,1290)*fade(y,460.,516.)*fade(y,659.,580.)
 bridge_map=(1.-fade(num[rc].astype(U),0.,3.))
 weight=np.maximum(face,bridge_map*.84)*fade(votes.astype(U),0.,1.62)
 a[rc]=mix(q,detail,weight)
 num[rc]=np.maximum(num[rc],u8(weight*8))
 # A second view of the same hair is visible below the sword.
 p=(112,122,1568,390);rc=region(k,*p);x,y=coords(k,p)
 extra,obs=linked('Hilt',k,rect=p)
 w=fade(y,332.,249.)*fade(x,122.,341.)*fade(x,1479.,1072.)
 s=fade(coverage(obs),1.6,41.)*w
 s*=.09+.88*fade(soft(num[rc].astype(U),7.),10.,.31)
 a[rc]=mix(a[rc],extra,s*.92)
 num[rc]=np.maximum(num[rc],u8(s*10))
 # Bridge the remaining hairline interstices, preserving the warm tints.
 p=(153,135,1653,836);rc=region(k,*p);x,y=coords(k,p)
 sub=a[rc].copy();cnt=num[rc]
 dot=U(sub[:,:,1])-soft(U(sub[:,:,1]),1.12)
 fine=(abs(dot)>17)&(cnt<6)&(y>232)&(y<603)
 veil=(cnt<1)|fine
 veil=cv.dilate(np.uint8(veil),None,iterations=1)>0
 restore=bridge(sub,veil,4,34.)
 # Brightest portions of the upper lock are partially under the crest.
 missing=fade(cnt.astype(U),1.2,0.)*fade(x,956.,1088.)*fade(x,1473.,1210.)*fade(y,625.,426.)
 restore=mix(restore,U([221,232,241]),missing*.27)
 a[rc]=restore
 # Restore the nib of the grip which only crosses the far-left gate on entry.
 p=(-318,72,-32,927);rc=region(k,*p);x,y=coords(k,p)
 sample=backmap(2259,k,p)
 trace=cv.remap(frame(2259),sample,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 # Crown begins at x154 in gate space. Keep well outside these white strokes.
 top=fade(sample[:,:,0],157.,104.)
 valid=fade(sample[:,:,1],122.,138.)*fade(sample[:,:,1],972.,935.)
 weight=fade(x,-67.,-140.)*np.maximum(top,1.-fade(y,407.,506.))*.92*valid
 a[rc]=mix(a[rc],trace,weight)
 # Suppress dotted ghost ink within fine strands that the crest covered in every view.
 p=(116,191,941,712);rc=region(k,*p);x,y=coords(k,p)
 shot=a[rc].copy();t0=U(shot[:,:,1])
 warm=shot[:,:,2].astype(U)-shot[:,:,0].astype(U)
 dot=(t0-soft(t0,3.34)>14.)&(warm<23.)&(t0>115.)
 dot&=(x<541.)|(y<443.)
 specu=(x<385)&(x>227)&(y>597)&(y<643)&(warm<24)&(t0>103)
 mark=cv.dilate(np.uint8(dot|specu),None,iterations=1)>0
 clear=bridge(shot,mark,4,17.)
 a[rc]=mix(shot,clear,blur(mark.astype(U),.73)*.76)
 publish(k,retina(a,.45))
def coverage(m):
 # Permit a wider transition on the open side of each crop.
 mask=np.uint8(m>0)
 return cv.distanceTransform(mask,cv.DIST_L2,5)
def overlay(k,x,y,obs):
 edge=coverage(obs)
 f=fade(edge,.8,22.)
 if k=='Hilt':
  f*=fade(x,485,619)*fade(x,1190,1123)
  f*=fade(y,334.,300.)
  f*=1.-.37*fade(x,686.,570.)*fade(y,205.,154.)
 elif k=='Sight':
  f*=fade(x,598,690)*fade(x,1340.,1210.)*fade(y,598,486)*fade(y,265.,308.)
 elif k=='Silk':
  f*=fade(x,559.,725.)*fade(x,1775.,1514.)*fade(y,678.,795.)
 return f
def song():
 k='Song';a,num=raw(k);x,y=coords(k)
 rng=np.random.default_rng(2031)
 # Where neither title ever lifts, fill the far paper using adjacent visible washes.
 hole=num==0
 dark=(a[:,:,1]<95)&(x>230)&(x<549)&(y>142)&(y<427)
 low=(a[:,:,1]<148)&(x>360)&(x<568)&(y>198)&(y<467)
 hole|=dark|low
 damage=(x>516)&(x<1502)&(y<485)
 # Upper and lower corners are visible only during the last pull.
 outside=(x<-53)|(x>1972)|(y<108)|(y>982)
 f=soft(a,17.)
 a=mix(a,f,fade(outside.astype(U),0.,1.)*.32)
 holes=(hole&~outside)&~damage
 if holes.any():
  a=bridge(a,holes,5,17.)
 for source in ['Hilt','Silk','Sight']:
  pic,evidence=linked(source,k)
  # In the inner part of the three repaired details, the recovered gaps
  # now have usable pigment as well. Retain that confidence through the mask.
  valid=soft(U(evidence>0),9.2)
  weight=np.uint8(valid>.079)
  if source=='Sight':
   weight=np.maximum(weight,np.uint8((x>627)&(x<1255)&(y>285)&(y<529)))
  t=overlay(source,x,y,weight)
  if source=='Hilt':
   # The broad shot has a pale red reflection along the guard.
   light=fade(x,700,525)*fade(y,192,343)
   pic=u8(pic+light[:,:,None]*U([-2.,-2.,6.]))
  if source=='Sight':
   # Keep the middle of the hair continuous over the two projective cutoffs.
   wide=fade(x,671.,776.)*fade(x,1277.,1190.)*fade(y,300.,327.)*fade(y,555.,528.)
   t=np.maximum(t,wide)
  if source=='Silk':
   # The dark trailing cloth is behind the glints, fully visible in the pan.
   t*=.92
  a=mix(a,pic,t)
  num=np.maximum(num,u8(t*15))
 # Blend torn paper just outside the picture into the gesso under the black ink.
 defect=(num<1)&(x>-70)&(x<1990)&(y>110)&(y<982)
 defect|=(x>1198)&(x<1441)&(y>242)&(y<473)&(a[:,:,1]<56)&(soft(a[:,:,1],8.)>103)
 defect|=(x>503)&(x<608)&(y>213)&(y<353)&(a[:,:,1]<57)&(soft(a[:,:,1],15.)>111)
 repair=cv.dilate(np.uint8(defect),None,iterations=2)>0
 b=bridge(a,repair,4,25.)
 clouds=dotfield(rng,extent(k),12)*2.4+dotfield(rng,extent(k),3)*1.2
 b=u8(b+clouds[:,:,None]*blur(repair.astype(U),2.6)[:,:,None])
 a=mix(a,b,blur(cv.dilate(repair.astype(U),None,iterations=2),.9))
 publish(k,retina(a,.18))
if __name__=='__main__':
 for name in sys.argv[1:] or SHOTS:
  {'Hilt':hilt,'Silk':silk,'Sight':sight,'Song':song}[name]()
  print(name,'finished',flush=True)
