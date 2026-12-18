"""Complete the missing vermilion edge and prepare independent, clean matte pieces."""
from forms import *
from clean import nearest
from measure import PROBES
def western(plate):
 # Extend the cool pigment behind the white frame. Fill caption pinholes first.
 r=region(-96,133,464,1040)
 a=plate[r].copy()
 x=X[r];y=Y[r]
 g=a[:,:,1].copy()
 floor=cv.medianBlur(g,23)
 mean=up(blur(area(g,(46,74)),1.2),(g.shape[1],g.shape[0])).astype(U)
 mark=((g.astype(U)-mean>12)&(x<279))|((g>=198)&(x<207)&(y>239))
 mark|=((y>468)&(y<561)&(x<405)&((g.astype(U)-floor>6)|(floor.astype(U)-g>7)))
 mark|=((x<70)&(y>379)&(y<783)&(abs(g.astype(U)-mean)>10))
 mark|=((x<231)&(y>860)&(g>155))
 mask=cv.dilate(np.uint8(mark),None,iterations=3)
 a=cv.inpaint(a,mask,6,cv.INPAINT_TELEA)
 # Gentle colour continuity under the thin overlaps of the upper branches.
 rng=np.random.default_rng(890)
 h,w=g.shape
 vapor=dotfield(rng,(w,h),31)+.45*dotfield(rng,(w,h),13)
 dry=blur(area(a,(31,60)),.78)
 smooth=up(dry,(w,h))
 amt=fade(x,344,138)*fade(y,192,389)*.71
 amt*=1.-.84*fade(x,83,212)*fade(y,687,801)
 b=a*(1.-amt[:,:,None])+smooth*amt[:,:,None]+(vapor*amt*1.8)[:,:,None]
 plate[r]=u8(b)
def ruby(plate,masks):
 # Far red edge of the scarf is behind both captions and white twig strokes.
 # Continue the silhouette and make a new vermilion wash; keep the visible pigments.
 r=region(1511,427,2016,786)
 x=X[r];y=Y[r];old=plate[r].astype(U)
 xp=[1511,1525,1545,1565,1585,1605,1625,1645,1665,1685,1705,1725,1745,1765,1785,1805,1825,1845,1865,1885,1905,1925,1945,1975,2016]
 a=np.interp(x,xp,[739,707,686,670,655,640,626,613,600,588,576,564,552,542,536,533,526,521,520,519,518,518,519,520,522])
 b=np.interp(x,xp,[774,752,739,726,711,696,678,662,647,632,618,604,593,583,574,569,561,556,553,551,549,549,550,555,563])
 rng=np.random.default_rng(8640);size=(x.shape[1],x.shape[0])
 noise=dotfield(rng,size,7)*.42+dotfield(rng,size,1)*.32
 u=fade(y-a+noise,-1.7,1.3)*fade(y-b+noise,1.8,-1.4)
 t=(y-a)/np.maximum(8,b-a)
 t+=noise*.021
 tail=fade(x,1696,1870)
 navy=fade(t+np.interp(x,[1660,1750,1800,1845,1865,1885,1905],[-.14,-.06,.0,.18,.46,.72,1.]),.85,.94)
 orange=fade(t,.21,.84)*fade(x,1870,1690)
 row=np.stack([74.+orange*8,94+orange*52,212+orange*26],axis=-1)
 row+=fade(x,1773,1632)[:,:,None]*np.float32([3.,1.,8.])
 row-=fade(t,.22,-.08)[:,:,None]*np.float32([7.,29.,31.])
 ink=dotfield(rng,size,(17,4))*3.1+1.8*dotfield(rng,size,2)
 indigo=np.float32([71,48,39])+fade(x,1888,1801)[:,:,None]*np.float32([36,21,12])
 pigment=row*(1.-navy[:,:,None])+indigo*navy[:,:,None]+ink[:,:,None]
 pigment-=36.*np.exp(-np.square((t-.038)/.045))[:,:,None]
 # Use the retained colour on undamaged portions. Where the white powder and
 # text overlap, complete the delayed colour break using the guide.
 wet=(old[:,:,2]-old[:,:,1]>46)&(old[:,:,2]-old[:,:,0]>67)
 usable=blur(wet.astype(U),1.)
 restoration=(1.-.71*usable)*fade(x,1659.,1719.)*u
 restoration=np.maximum(restoration,u*fade(x,1820,1869))
 finished=old*(1-restoration[:,:,None])+pigment*restoration[:,:,None]
 # Warm the lighter side of the paint ridge before the whitish powder is added.
 g=fade(x,1567,1660)*fade(x,1902,1862)*u*(1.-navy)
 finished+=g[:,:,None]*U([1.2,6.2,3.55])
 # Only keep the dark underside where it belongs. Erase text specks on the pale wash.
 sky=(1.-fade(u,0.,.23))*fade(x,1596,1828)*fade(y,419,462)*fade(y,609,566)
 away=(old[:,:,1]<190)|(old[:,:,0]>244)
 scratch=sky*away.astype(U)
 regionfill=fade(u,.32,0.)*fade(x,1655,1733)*fade(y,417,472)*fade(y,618,559)
 background=blur(old,8)
 cold=up(blur(area(np.maximum(old,218),(29,22)),.71),size)
 regionfill=np.maximum(regionfill,.9*scratch)
 finished=finished*(1.-regionfill[:,:,None])+cold*regionfill[:,:,None]
 plate[r]=u8(finished)
 m=masks['P04_Sash'][1]
 f=fade(x,1520,1590)
 m[r]=m[r]*(1-f)+clip(fade(u,.006,.19))*f
 # A thin blue cut crosses the ribbon on a higher layer.
 a=masks['P05_BlueArc'][1]
 band=fade(old[:,:,0]-old[:,:,2],-20,52)*fade(y,575,620)
 a[r]=np.maximum(a[r],band*fade(x,1586,1648)*fade(y,779,698)*fade(u,.6,0.))
def hem(a):
 # Recover the hem as it comes in at the bottom of the pullback. Earlier
 # observations in this region are attenuated by the dark optical spill.
 r=region(272,894,1630,1028)
 total=np.zeros_like(a[r],dtype=U)
 weight=np.zeros_like(total[:,:,0])
 for n,v in grab([1464,1467,1470,1472,1474,1475,1476]):
  y=align(v,n)[r].astype(U)
  ok=align(trusted(n,False),n,cv.INTER_NEAREST)[r].astype(U)/255
  ok*=1.-((X[r]>664)&(X[r]<826)&(y[:,:,1]>122))
  total+=y*ok[:,:,None];weight+=ok
 avg=total/np.maximum(.01,weight[:,:,None])
 sw=fade(Y[r],897,941)*fade(X[r],277,384)*fade(X[r],1605,1490)*fade(weight,0,2)
 a[r]=u8(avg*sw[:,:,None]+a[r]*(1.-sw[:,:,None]))
def despot(a):
 # The unlettered gap alone does not see this curl without the travelling glint.
 # Compare a soft-focus early view to the final dry remnants, over a local window.
 r=region(342,379,757,750)
 samples={}
 for n,p in grab([1331,1332,1472,1473,1474,1475,1476]):
  m=matrix(n,(342,379))
  samples[n]=warp(p,m,(415,371),True,cv.INTER_CUBIC).astype(U)
 early=.81*samples[1332]+.19*samples[1331]
 late=np.stack([samples[t] for t in range(1472,1477)])
 # A small asymmetric trim removes the few dark specks left on the curl.
 q=np.sort(late,axis=0)
 dry=q[3]*.42+q[2]*.4+q[4]*.18
 edge=blur(early-dry,1.2)[:,:,1]
 trace=np.minimum(np.abs(early[:,:,1]-dry[:,:,1]),np.abs(a[r][:,:,1].astype(U)-dry[:,:,1]))
 dirt=fade(trace,11.,36.)*fade(edge,6.,21.)*fade(X[r],637.,510.)
 dirt=blur(cv.dilate(dirt,None),1.2)
 clear=dry*(1.-dirt[:,:,None])+early*dirt[:,:,None]
 # Correct low-frequency light only, blending back to the recovered linework.
 prev=a[r].astype(U)
 error=blur(prev-clear,1.18)
 tint=fade(error[:,:,2],2.,22.)*fade(error[:,:,1],-1.,12.)
 cover=fade(X[r],378,414)*fade(X[r],740,657)*fade(Y[r],384,436)*fade(Y[r],729,655)
 tint=blur(cv.dilate(tint,None,iterations=4),3.8)*cover
 a[r]=u8(prev+(clear-prev)*tint[:,:,None])
def paintfield():
 a=load('study.png')
 masks0=masks()
 prior=a.copy()
 western(a)
 t=masks0['P06_FallingLock'][1]*fade(X,205,301)
 a=u8(a+(prior.astype(U)-a)*t[:,:,None])
 despot(a)
 hem(a)
 ruby(a,masks0)
 # Local relief of the paint ridge. Suppress codec steps without blurring the thin drawing.
 y=a.astype(U)
 c=fade(X,136,396)*fade(X,1884,1480)
 y+=.26*c[:,:,None]*np.clip(y-blur(y,1.45),-28.,28.)
 a=u8(y)
 put(QA/'clean.png',a)
 put(QA/'sash.png',u8(masks0['P04_Sash'][1]*255))
 put(QA/'blue.png',u8(masks0['P05_BlueArc'][1]*255))
 dump('clean_study',canon(a))
 return a,masks0
if __name__=='__main__':paintfield()
