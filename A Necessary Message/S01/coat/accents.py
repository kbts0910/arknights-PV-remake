"""Peripheral bristles for the cropped cape shot.
The right-edge streak, lower tip and tiny wind-borne chips are independent.
Run python -m coat.accents inside S01. Unexposed ink is transparent."""
from .wash import *
DEST=ROOT/'accents'
# Areas in picture coordinates, relative to the top of the 560-row aperture.
RIM={449:(1850,293,1920,435),462:(1820,482,1920,560),468:(1845,318,1920,458),
     471:(1816,257,1920,560),474:(1818,363,1920,560),477:(1792,211,1920,560),
     481:(1874,470,1920,554),484:(1875,421,1920,537),496:(1836,388,1920,560)}
TIP={471:(1279,517,1352,560),474:(1286,518,1347,560),477:(1253,507,1351,560),
     481:(1287,534,1351,560),484:(1243,514,1351,560),487:(1240,528,1331,560)}
AIR={477:(1248,454,1287,489),481:(1330,378,1363,416),487:(1269,341,1303,406),
     490:(1251,267,1282,303)}
BRUSH=[('Edge',RIM,30.62),('Fragment',TIP,30.66),('Chip',AIR,30.7)]
def entries(n):
 for label,table,z in BRUSH:
  if n in table:yield label,table[n],z
def pigment(n,label,box,q):
 x0,y0,x1,y1=box
 h,w=y1-y0,x1-x0
 rng=np.random.default_rng(71633+n+37*h)
 v,u=np.indices((h,w),dtype='float32')
 p=q[y0:y1,x0:x1].astype('float32')
 # Pressure and average hue only. Remove the pale fibre stock by estimating
 # the local white point. Furnish the tooth from a different paper sample.
 grey=p[:,:,1]
 ref=np.clip(cv.GaussianBlur(cv.dilate(grey,np.ones((9,9),'uint8')),(19,19),3.6)-6.,220.5,225.)
 wash=np.maximum(0.,ref-grey)
 tooth=field(rng,(h,w),2)
 grit=field(rng,(h,w),1)
 ink=smooth((wash-6.)/14.)*np.maximum(0.,wash-1.)
 ink=cv.remap(ink,u+.042*grit,v+.066*tooth,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 ink*=1.+.057*grit+.061*tooth
 value=np.clip(50.+.13*(grey-128.)+7.*tooth,18.,77.)
 value=np.minimum(value,np.maximum(7.,grey-11.))
 density=clip(ink/(223.-value))
 density*=smooth((v+.74*tooth)/4.)*smooth((u+1.2*tooth)/6.)
 if x1<1920:density*=smooth((w-1-u)/3.)
 if y1<560:density*=smooth((h-1-v)/4.)
 if label=='Chip':
  # Exclude the hair precisely. Only strokes beyond its own painted alpha
  # are printed, with no parent transformation inherited from the hair.
  prior=cv.imread(str(ROOT/'separate'/f'lock_{n}.png'),-1)[y0:y1,x0-900:x1-900,3]
  density*=1.-smooth((cv.dilate(prior,np.ones((3,3),'uint8')).astype(float)-6.)/24.)
  density*=smooth((wash-9.)/20.)
 blue=np.full_like(value,14.);red=np.full_like(value,-12.)
 if label=='Fragment':
  blue.fill(4.);red.fill(1.)
  if n==477:blue-=6.;red+=14.
 if n==477 and label=='Edge':
  # Vermilion fleck on the far right, above a cold dark dry-brush fan.
  amount=smooth((y0+v-212.)/65.)*smooth((457.-y0-v)/80.)
  blue+=amount*(-32.)
  red+=amount*47.
 if n==449:density=clip(density*1.36)
 if n==462:density=clip(density*1.14)
 out=u8(np.dstack([value+blue,value,value+red,255.*density]))
 out[out[:,:,3]<3]=0
 return out
def refine(n):
 sky=cv.imread(str(STORE/f'wash_{n}.png'),-1)
 yy,xx=np.indices(sky.shape[:2],dtype='float32')
 region=smooth((xx-54.)/220.)*smooth((368.-yy)/100.)
 # Increase only the cool cast. Preserve the old pressure for every
 # individual stroke. The last hold tapers into S02.
 power=np.interp(n,[446,449,452,456,465,477,487,490,496,499],[1.,7.,4.5,3.,4.1,6.1,5.4,7.1,5.5,.85])
 power*=np.interp(n,[446,449,452,465,477,490,493,496,499],[1.,1.4,1.66,1.93,2.,1.74,1.79,1.76,1.])
 live=(sky[:,:,3]>0).astype('float32')
 sky[:,:,0]=u8(sky[:,:,0]+power*region*live)
 sky[:,:,2]=u8(sky[:,:,2]+(2.6 if n<477 else 1.6)*region*live)
 return sky
def build():
 DEST.mkdir(exist_ok=True)
 from .shot import locks
 cap=cv.VideoCapture(str(ROOT.parents[1]/'A Necessary Message.mp4'))
 cap.set(1,446)
 for n in range(446,500):
  assert cap.grab()
  if n not in locks:continue
  q=cap.retrieve()[1][256:816]
  assert cv.imwrite(str(DEST/f'Sky_{n}.png'),refine(n))
  for name,box,z in entries(n):
   lay=pigment(n,name,box,q)
   print(name,n,round(float(lay[:,:,3].sum()/255),1),flush=True)
   assert cv.imwrite(str(DEST/f'{name}_{n}.png'),lay)
 cap.release()
if __name__=='__main__':
 cv.setNumThreads(3)
 build()
