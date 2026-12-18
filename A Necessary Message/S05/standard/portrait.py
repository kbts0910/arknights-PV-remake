"""Second portrait. The material palette is reconstructed after removing type.
The upper head and hand contours use the registered earlier portrait. Additional
drawings complete the newly exposed cloak, clouds, fingers and ribbon turns.
"""
from surface import *
from Studio.layers import Stack,Scene,state
import json
ART=D/'paint'
def matte_from_portrait():
 config=json.loads((PREV/'body.json').read_text(encoding='utf8'))
 M=np.loadtxt(R/'previous.csv',delimiter=',')
 s=M[0,0]
 for obj in config['layers']:
  name=obj['name']
  if not name.endswith('_1334') or name[:3] in ['P01','P02']:continue
  x,y,*_=state(obj['keys'],1412)
  x=M[0,2]+(x+96)*s
  y=M[1,2]+(y+256-64)*s
  img=read(ROOT/obj['file'])
  # Antialias the contour and registered hairline strokes separately.
  m=c.GaussianBlur(img,(5,5),.77)
  u0,v0=int(x)-3,int(y)-3
  w,h=round(img.shape[1]*s)+6,round(img.shape[0]*s)+6
  a=c.warpAffine(m,np.float32([[s,0,x-u0],[0,s,y-v0]]),(w,h))
  base=np.zeros((H,W),np.float32)
  k=crop(base,u0,v0,w,h)
  valid=unit((a[:,:,3].astype('float32')-13)/239.)
  yy,xx=np.indices(valid.shape)
  valid*=unit((512.-yy-v0)/13.)*unit((u0+xx-228.)/9.)*unit((1136.-xx-u0)/10.)
  k[:]=valid
  yield name.split('_')[1],base,obj['z']+8,(u0,v0,a)
def paths():
 # The sleeve crosses in front of the wind-facing coat. The blue stroke crosses
 # above the vermilion loop but falls behind the hair.
 return [
 ('Knuckles',21.28,1.0,[(642,468),(660,458),(674,465),(682,453),(696,431),(733,432),(743,478),(758,473),(767,496),(756,522),(734,546),(718,577),(672,551),(664,500)]),
 ('Cuff',21.19,1.1,[(653,498),(682,520),(713,550),(756,511),(783,557),(784,610),(761,640),(711,606),(677,591)]),
 ('Sleeve',15.4,1.6,[(503,490),(523,532),(540,558),(580,647),(619,708),(648,705),(737,648),(775,615),(705,587),(663,519),(627,458),(520,435)]),
 ('Bodice',14.2,1.6,[(594,444),(794,412),(865,482),(855,502),(873,592),(810,574),(804,601),(858,674),(852,781),(791,765),(761,711),(662,730),(566,642),(501,536),(498,487)]),
 ('Coattail',13.19,1.5,[(578,643),(570,653),(495,721),(419,771),(384,786),(326,811),(284,852),(281,903),(225,941),(170,1018),(927,1018),(897,886),(967,830),(945,803),(976,775),(928,700),(887,623),(871,588),(847,501),(802,536),(773,626),(657,668)]),
 ('TrailingLock',13.23,1.2,[(341,406),(359,399),(396,436),(425,464),(458,482),(472,512),(442,571),(389,554),(379,531),(420,535),(443,501),(404,482),(366,461)]),
 ('ScarletLoop',12.15,1.25,[(1060,296),(1114,289),(1148,286),(1202,291),(1238,309),(1310,367),(1397,440),(1485,521),(1530,563),(1587,663),(1618,783),(1594,822),(1514,902),(1435,940),(1241,966),(1247,944),(1322,919),(1383,909),(1475,887),(1560,810),(1597,753),(1586,681),(1567,639),(1544,612),(1550,655),(1569,681),(1531,657),(1490,587),(1461,556),(1416,518),(1358,453),(1287,393),(1210,333),(1167,310),(1139,302),(1094,310)]),
 ('AzureStroke',12.6,1.4,[(1029,330),(1097,369),(1138,377),(1184,380),(1242,357),(1299,305),(1324,281),(1356,246),(1387,205),(1301,342),(1267,370),(1218,418),(1174,450),(1211,395),(1223,375),(1162,399),(1089,397),(1048,364)]),
 ('Needle',11.0,1.7,[(1142,248),(1220,220),(1375,151),(1506,78),(1510,132),(1415,193),(1363,237),(1364,219),(1392,184),(1256,231),(1187,255)]),
 ('BlueRidge',10.4,1.9,[(1401,363),(1412,308),(1449,290),(1502,245),(1508,198),(1540,152),(1582,192),(1609,252),(1562,286),(1554,312),(1489,355)]),
 ('IceLeft',7.7,2.6,[(-50,186),(82,207),(124,253),(143,300),(194,306),(154,351),(179,365),(241,393),(261,458),(248,502),(198,517),(185,580),(142,617),(58,585),(-20,555)]),
 ('Flecks',7.4,1.8,[(73,621),(139,586),(199,568),(269,528),(336,629),(299,654),(230,646),(161,682),(80,669)]),
 ('GoldCloud',7.1,2.8,[(1282,61),(1565,37),(1655,199),(1580,357),(1574,488),(1532,584),(1454,559),(1467,655),(1390,692),(1363,733),(1275,652),(1318,573),(1291,539),(1291,476),(1363,453),(1380,345),(1368,240)]),
 ('Foam',6.9,2.3,[(806,411),(900,436),(932,415),(1031,457),(1172,522),(1154,645),(1115,681),(1098,635),(1004,614),(955,709),(893,735),(843,539)]),
 ('Slate',6.2,2.3,[(-51,503),(84,613),(129,689),(230,764),(384,703),(538,727),(728,658),(844,704),(709,1019),(-36,1040)])]
def rgba(im,a):
 return np.dstack((u8(im),u8(255*unit(a))))
def region(mask,pad=5):
 x,y,w,h=c.boundingRect((mask>.009).astype('uint8'))
 assert w and h
 l=max(x-pad,0);r=min(x+w+pad,W);t=max(y-pad,0);b=min(y+h+pad,H)
 return np.s_[t:b,l:r],X+l,Y+t
def color_beneath(pic,opaque):
 # Repaint the concealed material on the next plane. Large areas are blended
 # with a broad brush and only a narrow margin remains through the soft contour.
 h,w=opaque.shape
 k=min(13,max(3,min(h,w)//18))
 m=c.erode(np.uint8(opaque>.93),np.ones((5,5),'uint8'))
 if not m.any():return
 ht,wt=max(4,h//k),max(4,w//k)
 plate=c.resize(pic,(wt,ht),interpolation=c.INTER_AREA)
 cut=c.resize(m*255,(wt,ht),interpolation=c.INTER_AREA)>100
 if cut.all():return
 small=c.inpaint(plate,cut.astype('uint8'),3,c.INPAINT_NS)
 yy,xx=np.indices((h,w))
 rng=np.random.default_rng(6774)
 texture=(rng.normal(size=(h,w))*.95+1.2*np.sin(yy/13.-xx/38.))[:,:,None]
 underlying=c.resize(small,(w,h),interpolation=c.INTER_CUBIC)
 pic[:]=mix(pic,underlying+texture,m)
def portrait():
 art,valid=collect()
 n=1760
 st=Stack(ART,n,n,0,(1920,1080))
 masks=list(matte_from_portrait())
 for name,z,sigma,pts in paths():masks.append((name,area(art.shape,pts,sigma),z,None))
 # Isolate high-frequency brushwork from the first portrait at native scale.
 colors=np.zeros(art.shape,np.uint8)
 rng=np.random.default_rng(771)
 for name,mask,z,prev in sorted(masks,key=lambda tup:-tup[2]):
  region_i,x,y=region(mask,12)
  m=mask[region_i]
  p=art[region_i]
  pigment=p.copy()
  if prev is not None and name not in ['Backlight','Horizon','BlueArc','FallingLock']:
   TX,TY,sample=prev
   h,w=sample.shape[:2]
   src=np.zeros_like(art)
   crop(src,TX,TY,w,h)[:]=sample[:,:,:3]
   q=src[region_i]
   reliable=unit((m-.68)/.31)*unit((32.-np.abs(p.astype('float32')-q).mean(axis=2))/23.)
   stroke=q.astype('float32')-c.GaussianBlur(q,(7,7),1.3)
   pigment=mix(pigment,q+stroke*.33,reliable*.32)
  phase=pigment
  st.still('Prayer'+name,rgba(phase,m),z,x=x,y=y)
  colors[region_i][(m>.61)&(colors[region_i].max(2)==0)]=rng.integers(35,226,3)
  color_beneath(p,m)
 # Paper is split into three independently lit bands of pigment. The feathered
 # overlap hides the seam when sharp focus returns.
 for j,(l,r) in enumerate([(0,815),(674,1482),(1375,W)]):
  base=art[:,l:r].copy()
  weight=np.ones(base.shape[:2],'float32')
  if l>0:
   a=np.linspace(0.,1.,84)
   weight[:,:84]=a*a*(3.-2.*a)
  st.still(('PrussianPaper','PearlPaper','TwilightPaper')[j],rgba(base,weight),1.+.3*j,x=X+l,y=Y)
 st.dump('portrait.json')
 save(R/'regions.jpg',fit(mix(art,colors,np.float32(colors.max(axis=2)>0)*.72),.65))
 sc=Scene([ART/'portrait.json'],origin=0,h=1080,bg=8)
 picture=sc.render(n)
 save(R/'PortraitBase.jpg',picture[132:948])
 print(len(st.layers),'portrait elements')
if __name__=='__main__':portrait()
