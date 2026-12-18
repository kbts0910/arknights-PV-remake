"""Back-view and turning poses. Each exposure has independent hair and cloth pieces."""
from mask import *
A=D/'turn'
PARTS={'SnowSpark':225,'HighCollar':191,'TipLeft':186,'WindRight':185,'Temple':182,
       'Crest':181,'RearCrest':179,'BrowLash':178,'Face':175,'Neck':173,
       'Crown':170,'Sleeve':160,'StormFlap':157,'Yoke':154,'Mantle':151,
       'FarSleeve':147,'PaleLock':145}

class Cels:
 def __init__(self,n,img,st=None):
  self.n=n;self.first=n;self.last=n+int(n+1 in HOLDS)
  self.rgba=img
  self.alpha=img[:,:,3].copy()
  self.items=[]
  self.st=st
 def store(self,name,rgba,x,y):
  if rgba.size==0 or rgba[:,:,3].max()<3:return
  x0,y0,x1,y1=bbox(rgba[:,:,3],1)
  piece=rgba[y0:y1,x0:x1].copy()
  piece[piece[:,:,3]==0,:3]=0
  pos=x+x0+X0,y+y0
  self.items.append((name,piece,*pos))
  if self.st is not None:
   self.st.still(name+'_'+str(self.n),piece,PARTS[name],self.first,self.last,pos[0],pos[1]+132)
 def take(self,name,pts=None,soft=1.3,smooth=False,mask=None):
  if pts is not None:
   v=curve(pts) if smooth else np.float32(pts).reshape(-1,2)
   v=v-np.float32([X0,0]);pad=round(3*soft+1)
   x0,y0=np.maximum([0,0],np.floor(v.min(0)).astype(int)-pad)
   x1,y1=np.minimum([W,H],np.ceil(v.max(0)).astype(int)+pad+1)
   if x1<=x0 or y1<=y0:return
   gate=poly(v,soft,(int(y1-y0),int(x1-x0)),(x0,y0))
   if mask is not None:gate*=mask[y0:y1,x0:x1]
  else:
   if mask is None:gate=1.;x0=y0=0;x1=W;y1=H
   else:
    x0,y0,x1,y1=bbox(mask>.001,2)
    gate=mask[y0:y1,x0:x1]
  a=self.alpha[y0:y1,x0:x1]
  if not a.size:return
  w=u8(a*gate)
  rgba=self.rgba[y0:y1,x0:x1].copy()
  rgba[:,:,3]=w
  # The lower drawing remains opaque under the feathered 1-3 px seam.
  # Solve the residual opacity elsewhere, especially in fine semi-transparent hair.
  a[:]=u8((a.astype('float32')-w)*255./np.maximum(1.,255.-w))
  self.store(name,rgba,x0,y0)

def crests(cel,src,n,mid,yt,yc):
 # The nearer horn snaps across the crown as the head turns.
 mask=fade(src[:,:,1].astype('float32'),221.,184.)
 if n>=2596:mask=fade(src[:,:,1].astype('float32'),249.,208.)
 if n<=2573:
  q=(yc-yt)/379.
  x=mid-145*q
  cel.take('Crest',[436,-24,mid-70,-24,x+53,yt+26,x-11,yt+102,x-30,yt+139,x-94,yt+120,438,yt+103],1.2,mask=mask)
 else:
  # tip, forward and backward root, lower fork and return to the tip
  p=tween({
    2574:[788,-25,911,-19,911,94,889,171,846,226,789,196,781,100],
    2576:[824,-24,943,-24,932,102,919,178,851,231,843,176,840,121],
    2578:[913,-26,1028,-30,982,78,969,175,886,224,877,174,878,115],
    2580:[1014,-26,1143,-24,1053,95,1056,159,946,226,943,171,953,113],
    2582:[1092,-22,1251,-15,1173,103,1142,158,1024,228,1010,185,1008,120],
    2584:[1226,-19,1350,-12,1264,111,1240,165,1088,231,1070,175,1055,117],
    2587:[1310,-32,1432,-6,1313,121,1277,174,1122,237,1102,184,1086,121],
    2593:[1326,-32,1454,-15,1335,116,1316,173,1138,246,1118,180,1105,124]},n)
  cel.take('Crest',p,1.2,mask=mask)
 if n<=2584:
  if n<=2572:
   q=(yc-yt)/379.
   x=mid+149*q
   pts=[mid+72,-24,1444,-24,1447,yt+119,x+66,yt+124,x+32,yt+158,x+2,yt+94,x-37,yt+33]
  else:
   pts=tween({
    2572:[1098,-22,1407,-19,1402,197,1200,228,1135,226,1108,172,1096,107],
    2575:[1131,-26,1370,-18,1310,177,1198,215,1120,190,1095,161,1091,130],
    2577:[1135,-29,1301,-19,1250,138,1166,166,1116,174,1078,142,1071,120],
    2579:[1102,-32,1242,-18,1157,108,1129,147,1098,147,1060,116,1056,102],
    2581:[1068,4,1139,11,1123,82,1089,117,1061,109,1038,101,1030,66],
    2584:[965,12,1038,23,1030,62,1017,81,1001,80,976,85,969,62]},n)
  cel.take('RearCrest',pts,1.3,mask=mask)

def hair(cel,src,n,mid,yt,yc):
 h=yc-yt
 if n<=2573:
  wh=np.interp(n,[2482,2515,2530,2555,2573],[204,195,184,186,190])
  x=mid-wh
  cel.take('TipLeft',[417,yt+.29*h,x+19,yt+.32*h,x-2,yt+.62*h,x+16,yt+.834*h,x+78,yc+12,417,yc+29],1.8)
  x=mid+wh
  cel.take('WindRight',[1456,yt+.29*h,x-31,yt+.31*h,x+4,yt+.57*h,x+4,yt+.73*h,x-24,yt+.91*h,x-70,yc+8,1456,yc+27],1.8)
 else:
  l=tween({
   2574:[533,238,846,204,815,336,818,393,866,449,833,483,558,514],
   2577:[555,165,844,131,797,291,825,372,871,433,837,476,558,522],
   2580:[598,124,853,107,830,257,834,346,863,414,805,529,576,539],
   2583:[617,150,837,201,824,274,843,339,857,441,856,510,618,550],
   2586:[605,145,838,173,822,290,858,361,881,428,850,493,627,558],
   2593:[598,110,862,143,814,262,837,358,874,407,848,497,649,562]},n)
  r=tween({
   2574:[1404,134,1149,174,1172,261,1163,343,1123,410,1090,456,1368,468],
   2578:[1351,111,1106,160,1155,259,1133,347,1093,384,1064,454,1331,458],
   2582:[1365,160,1154,204,1189,259,1165,326,1126,391,1116,446,1364,452],
   2586:[1390,197,1128,244,1157,282,1190,335,1149,394,1086,458,1378,444],
   2593:[1381,216,1067,234,1153,284,1206,342,1187,394,1113,453,1378,449]},n)
  cel.take('TipLeft',l,1.45)
  cel.take('WindRight',r,1.6)
  if n>=2580:
   # A longer frontal section lies over the eye and under the exposed horn.
   p=tween({
    2580:[854,73,889,67,927,101,945,203,951,294,924,332,893,308,837,276],
    2584:[846,91,889,66,949,64,959,196,1013,243,1034,321,946,300,869,304],
    2587:[842,123,902,56,953,43,969,169,1024,251,1104,314,1004,283,865,307],
    2593:[853,128,909,56,969,43,977,167,1037,259,1104,306,1013,288,877,311]},n)
   cel.take('Temple',p,2)
   cel.take('BrowLash',eye(n),1.5,smooth=True)
  if n>=2579:cel.take('Face',face(n),2.5,smooth=True)
 if n<2583:
  # Skin at the nape, visible through gaps under the dark tips.
  warm=fade(src[:,:,2].astype('float32')-src[:,:,0],12.,29.)*fade(src[:,:,1].astype('float32'),126.,165.)
  cel.take('Neck',[mid-185,yc-71,mid+176,yc-71,mid+148,yc+9,mid-136,yc+9],1.,mask=warm)
 cel.take('Crown',[476,-13,1463,-13,1440,yc-18,mid+190,yc+1,mid-5,yc+7,mid-164,yc+3,458,yc-16],1.1)

def cloth(cel,src,n,mid,yt,yc,ys):
 row=LAND[n-NEAR]
 xl,xr=float(row[9]),float(row[10])
 if n>=2581:
  # At the shoulder some of the pale strand passes behind the figure.
  tail=long_wind(n)
  edge=tween({
   2581:[870,839,814,789,769,767,755],
   2583:[882,847,822,804,775,770,758],
   2586:[900,867,850,808,782,770,758],
   2593:[911,870,847,811,786,776,758]},n)
  xc=np.interp(Y,[546,590,620,650,692,750,816],edge).astype('float32')
  gate=np.maximum(fade(Y,566.,548.),fade(X-xc,5.,-5.))
  cel.take('PaleLock',mask=tail*gate)
 if n<=2579:
  # A folded sleeve lies under the yoke. At the back of the turn it narrows
  # and disappears behind the rotating shoulder.
  q=fade(n,2572,2580)
  top=xl+136-92*q
  tie=xl+25-38*q
  pts=[xl-170,ys-26,top,ys-21,top-60,ys+40,tie,ys+117,tie-48,775,tie-74,835,xl-221,835]
  cel.take('FarSleeve',pts,1.8)
 else:
  shoulder=tween({
    2580:[849,537,889,544,899,582,925,682,936,777,917,846,816,847,786,755,806,628],
    2583:[870,540,923,548,951,587,996,700,1000,794,994,839,811,837,814,768,849,633],
    2586:[880,546,943,548,972,594,1017,694,1033,785,1007,827,805,833,816,774,848,632],
    2593:[883,545,958,545,989,598,1026,699,1040,786,1001,829,797,839,819,766,856,633]},n)
  cel.take('Sleeve',shoulder,1.8,smooth=True)
 # The right-facing wind panel changes tension after, not with, the shoulder.
 xt=xr-77
 if n>=2578:
  p=tween({2578:[1199,1240,1360],2584:[1196,1233,1350],2593:[1186,1239,1334]},n)
  xt=p[0]
  pts=[xt,ys+2,1656,ys+8,1656,859,p[2],859,p[1],667]
 else:
  xt=mid+np.interp(n,[2482,2504,2524,2534,2557,2576],[223,199,217,204,207,205])
  pts=[xt,ys+12,1656,ys+5,1656,865,xt+149,865,xt+105,762,xt+74,665]
 cel.take('StormFlap',pts,2.1)
 if n<=2576:
  xx=xl+85
  cel.take('Yoke',[xx+50,ys-45,mid+181,ys-51,xt+38,ys+115,mid+71,ys+145,mid-100,ys+140,xx-30,ys+118],2.2)
 else:
  cel.take('Yoke',[860,ys-30,1210,ys-53,1275,665,1097,694,907,694],2.2)
 cel.take('Mantle')

def pieces(n,src,bg,st=None):
 src=src[:,X0:X1].copy()
 bg=bg[:,X0:X1].copy()
 img,flakes=silhouette(src,bg,n)
 mid,yt,yc,ys=centers(n)
 cel=Cels(n,img,st)
 if flakes is not None:cel.store('SnowSpark',flakes,0,303)
 cel.take('HighCollar',collar(n,mid,yc,ys),1.8)
 crests(cel,src,n,mid,yt,yc)
 hair(cel,src,n,mid,yt,yc)
 cloth(cel,src,n,mid,yt,yc,ys)
 return cel

def paint(first=NEAR,last=FAR-1):
 field=Scene([D/'meadow/layers.json'])
 st=stack(A,first,last)
 for n,src in active(n for n in range(first,last+1) if hold(n)==n):
  cel=pieces(n,src,field.render(n),st)
  print(n,' '.join('%s%dx%d'%(l,a.shape[1],a.shape[0]) for l,a,x,y in cel.items),flush=True)
 st.dump('layers.json' if (first,last)==(NEAR,FAR-1) else 'block%d.json'%first)

def drawer(ids):
 field=Scene([D/'meadow/layers.json'])
 bgr={'Crest':(224,163,58),'RearCrest':(229,125,54),'TipLeft':(123,129,204),
      'WindRight':(49,176,198),'PaleLock':(114,119,238),'Crown':(144,188,195),
      'Face':(153,187,213),'Temple':(133,188,213),'BrowLash':(66,145,203),
      'Neck':(156,107,186),'HighCollar':(113,173,91),'Mantle':(61,62,145),
      'Yoke':(47,82,173),'Sleeve':(134,99,140),'FarSleeve':(147,116,103),
      'StormFlap':(125,113,57),'SnowSpark':(255,255,255)}
 maps=[]
 for n,src in active(ids):
  bg=field.render(n)
  v=np.full((816,1920,3),39,'uint8')
  cel=pieces(n,src,bg)
  for name,img,x,y in reversed(cel.items):
   tile=img.copy()
   tile[:,:,:3]=u8(.12*img[:,:,:3]+.88*np.float32(bgr[name]))
   over(v[y:y+img.shape[0],x:x+img.shape[1]],tile)
   over(bg[y:y+img.shape[0],x:x+img.shape[1]],img)
  print(n,round(c.absdiff(src,bg).mean(),3),
        ' '.join('%s%d'%(name,round(img[:,:,3].sum()/255.)) for name,img,x,y in cel.items),flush=True)
  save(R/'pieces'/('join%d.jpg'%n),bg)
  plate=fit(v[:,X0:X1],.409)
  c.putText(plate,str(n),(5,21),0,.58,(92,207,238),1,c.LINE_AA)
  maps.append(plate)
 save(R/'Tailor.jpg',np.vstack([np.hstack(maps[i:i+3]) for i in range(0,len(maps),3)]))
if __name__=='__main__':
 if len(sys.argv)<2:paint()
 elif sys.argv[1]=='test':drawer([2482,2496,2524,2553,2569,2575,2578,2581,2583,2586,2593,2598])
 else:paint(int(sys.argv[1]),int(sys.argv[2]))
