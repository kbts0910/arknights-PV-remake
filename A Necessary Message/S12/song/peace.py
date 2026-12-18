"""Silver plate and the small right-hand counterprint in the portrait.

The vertical PEACE, metallic ornament and flipped labels have one measured
advance. The white blade, black WILL COME and the earlier THE BATTLES
occupy independent plates and travel at different speeds.
"""
from pigment import *
FIRST=4378;LAST=4416
LEFT=(0,0,523,1080)
SWORD=(1055,451,1691,618)
MOTTO=(1400,487,1920,583)
SILVER=U([249.,248.,254.])
P_X=[207,206,205,204,203,203,201,199,198,196,195,195,194,192,190,189,188,188,187,184,184,182,182,180,179,178,176,175,172,167,164,160,157,152,146,139,128,111,80]
def anchor(n):
 # Left edge of the P. The late exposure smears heavily to the left.
 return float(P_X[n-FIRST])
def offset(n):return anchor(n)-189.,0.
def body_mask(t,r):
 x,y=rectmap(LEFT)
 off=anchor(t)
 cloud=band(x,off-4.,off+272.,r)*band(y,42.,1017.,r+2.)
 mark=band(x,0.,off+2.,r)*band(y,278.,806.,r+4.)
 # Hairline at each end of the dry-grain ornament.
 mark+=band(x,off-62.,off+.5,r)*band(y,223.,278.,r)
 mark+=band(x,off-59.,off+.5,r)*band(y,824.,855.,r)
 label=band(x,0,off+82.,r)*band(y,112.,123.,r)
 label+=band(x,off-36.,off-13.,r)*band(y,164.,181.,r)
 label+=band(x,off+56.,off+72.,r)*band(y,159.,263.,r)
 return [cloud,clip(mark),clip(label)]
def initial():
 sc=scene(['march','air'])
 records=[]
 for n,v in grab([4380,4384,4387,4390,4392,4393,4396,4400,4405]):
  ref=sc.render(n)[box(LEFT)]
  value=v[box(LEFT)]
  a,d=density(ref,value,SILVER)
  light=fade(U(gray(value)),144.,226.)
  g=a*light*fade(a,.091,.42)
  records.append((offset(n),g,fade(d,27.,101.)))
 g=pools(records,records[0][1].shape)
 body,mark0,fine=body_mask(4393,13.)
 g*=np.maximum.reduce([body,mark0,fine])
 put(QA/'peace_relief.png',u8(g*255.))
 dump('peace_relief',cv.cvtColor(u8(g*255.),cv.COLOR_GRAY2BGR))
@lru_cache(1)
def silver():return U(load('peace_relief.png'))/255.
def lettering(plan,n,base,img):
 x,y=rectmap(LEFT)
 k=shifted(silver(),offset(n))
 exp=max(0,n-4409)
 tol=9+exp*2
 cloud,ornament,label=body_mask(n,tol)
 near=np.maximum.reduce([cloud,ornament,label])
 u=base[box(LEFT)];q=img[box(LEFT)]
 # Strong glare on paper can resemble a second press. Keep its measured
 # density only where the stencil has a neighbouring stroke.
 gate=contour(k,tol,1.4)
 if n<4386:gate=np.maximum(gate,contour(k,16,1.4))
 if n>=4412:
  dilate=cv.dilate(k,np.ones((1,2*tol+17),np.uint8))
  gate=np.maximum(gate,fade(dilate,.001,.14))
 if n>=4415:gate=np.maximum(gate,near)
 if n==4416:gate=window(LEFT,0.,28.,390.,1028.,14.)
 col=SILVER
 press=print_ink(u,q,k,gate,True,col,pre=.14)
 strong=fade(U(gray(q)),141.,231.)
 press*=np.maximum(.71*fade(k,.025,.17),strong)
 # Soft, thin sparks broken by horizontal lithographic lines are part
 # of the ornament. Keep these on their own plate.
 link=anchor(n)-1
 idx=1.*(x<link)
 margin=(y>208)&(y<301)&(x>link-27)&(x<link+8)
 idx[margin]=1.
 owner=np.uint8(idx)
 motto=(y>101)&(y<134)&((x<link-28)|(x>link+11))
 motto|=(y>151)&(y<202)&(x<link)
 motto|=label>.68
 owner[motto]=2
 for i,tag in enumerate(('PEACE','Ornament','Inscription')):
  mark(plan,'B.Silver.'+tag,n,15.11+i*.03,LEFT,col,press*(owner==i),['title','halftone','fine_print'][i])
def blade(plan,n,base,src):
 ref=base[box(SWORD)];v=src[box(SWORD)]
 x,y=rectmap(SWORD);d=anchor(n)-189.
 start=1219.+d
 near=band(x,start-15.,start+400.,11.)*band(y,521.,549.,12.)
 hand=band(x,start+56.,start+104.,14.)*band(y,488.,579.,11.)
 if n>4413:hand=band(x,start+34.,start+120.,18.)*band(y,483.,584.,13.)
 core=band(x,start+1.,start+347.,4.)*band(y,531.,539.,3.)
 limb=78.+start+np.abs(y-534.)*.31
 core=np.maximum(core,band(x,limb-3.,limb+2.,3.)*band(y,494.,575.,4.))
 demand=np.maximum(near,hand)
 if n==4416:demand=np.maximum(demand,window(SWORD,1081,517,1518,550,17.))
 q=print_ink(ref,v,core,demand,True,SILVER,pre=.15)
 q*=np.maximum(fade(U(gray(v)),186.,237.),fade(core,.1,.62))
 mark(plan,'B.Steel.Blade',n,15.35,SWORD,SILVER,q,'white_ink')
def caption(plan,n,base,src):
 v=src[box(MOTTO)]
 ref=base[box(MOTTO)]
 x,y=rectmap(MOTTO)
 tx=[4378,4379,4384,4392,4396,4400,4406,4410,4412,4414,4415,4416]
 lo=np.interp(freeze(n),tx,[1706.,1688.,1674.,1662.,1654.,1647.,1634.,1620.,1612.,1592.,1575.,1470.])
 hi=np.interp(freeze(n),tx,[1910.,1903.,1875.,1859.,1855.,1849.,1838.,1828.,1819.,1807.,1798.,1782.])
 support=band(x,lo,hi,13.)*band(y,516.,545.,12.)
 b=float(np.interp(freeze(n),[4378,4382,4389,4399,4409,4416],[63.,78.,83.,88.,95.,92.]))
 color=U([b,b-1.,b+7.])
 a,_=density(ref,v,color)
 a*=fade(a,.02,.12)*support*fade(U(gray(ref)),82.,165.)
 mid=lo+.402*(hi-lo)
 for i,(tag,selector) in enumerate([('WILL',x<mid),('COME',x>=mid)]):
  mark(plan,'B.Roman.'+tag,n,15.5+i*.03,MOTTO,color,a*selector,'title')
def build():
 sc=scene(['sweep','glints','strife_bridge','march','air'])
 plan=Plan()
 for n,v in grab(samples(range(FIRST,LAST+1))):
  a=sc.render(n)
  lettering(plan,n,a,v)
  blade(plan,n,a,v)
  caption(plan,n,a,v)
  if n%5==0:print('silver',n,flush=True)
 plan.finish('peace')
if __name__=='__main__':
 if len(sys.argv)==1:initial()
 else:build()
