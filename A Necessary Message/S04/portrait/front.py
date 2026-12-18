"""A two-lobed petal and the dark, blue-edged matte bars."""
from art import *
def ember(plan):
 # Smaller, more out-of-focus companion at the lower right. Its long side trails the tip.
 mark='M46 81 Q45 72 58 56 C69 46 83 55 77 69 Q73 79 46 81 Z'
 core=shape(mark,where=(0,0),size=(140,129),feather=1.85)
 x,y=np.meshgrid(np.arange(140,dtype=U),np.arange(129,dtype=U))
 dx=x-73.;dy=y-58.
 haze=np.exp(-.5*(((dx-dy)/23.)**2+((dx+dy)/16.)**2))
 detail=clip(.98*core+.34*haze*(1.-core))
 ref=save('P19_Ember',paint(U([215,231,244]),detail))
 taps=U([[1327,1418,868],[1330,1397,871],[1332,1385,874],[1335,1377,875],[1337,1366,874],
  [1339,1358,882],[1341,1349,886],[1342,1344,887],[1345,1330,887],[1347,1324,892],
  [1349,1317,893],[1351,1307,895],[1353,1295,900],[1355,1293,902],[1357,1283,905],
  [1359,1272,910],[1361,1266,912],[1363,1258,915],[1365,1247,914],[1367,1240,920],
  [1369,1237,924],[1371,1226,927],[1373,1218,933],[1375,1211,932],[1377,1202,938],
  [1379,1195,944],[1381,1188,946],[1383,1181,949],[1385,1178,952],[1387,1173,959],[1390,1158,967],[1395,1137,981]])
 keys=[]
 for n in range(1327,1396):
  j=n-int(n in HOLD)
  h,k=[float(np.interp(j,taps[:,0],row)) for row in taps.T[1:]]
  s=np.interp(j,[1327,1357,1373,1395],[1.06,1.,.98,.94])
  a=fade(j,1327.,1334.)*fade(j,1395.,1389.)
  keys.append(key(n,h-62.*s,k-66.*s,s,a))
 plan.place('P19_Ember',ref,14.62,keys)
def petal():
 values=np.loadtxt(str(QA/'petal.csv'),delimiter=',')
 pos=[]
 for n,score,x,y,*rest in values:
  q=cv.invertAffineTransform(matrix(int(n)))@[x,y,1.]
  d=n-sum(i<=n for i in HOLD)
  pos.append([n,d,*q])
 a=np.asarray(pos)
 reliable=(a[:,0]>=1344)&(values[:,1]>260)
 p=np.polyfit(a[reliable,1],a[reliable,2:],1)
 line=a[:,1,None]*p[0]+p[1]
 v=fade(a[:,0],1331,1339)[:,None]
 v*=fade(values[:,1],420,700)[:,None]
 centers=line+np.clip(a[:,2:]-line,-10.,10.)*v
 # Work at twice the source resolution to keep a smooth leading edge.
 spec='M13 73 C14 58 24 36 39 37 L47 38 C53 24 62 9 78 8 Q90 8 99 16 Q117 16 119 32 C120 49 106 76 89 86 C77 95 54 90 36 89 Q13 88 13 73 Z'
 a=shape(spec,where=(0,0),size=(135,108),feather=1.45)
 rgb=U([222,234,244])
 offset=np.arange(108)[:,None]*.033
 color=np.broadcast_to(rgb-offset[:,:,None],(*a.shape,3))
 point=np.float32(np.where(a>.5)[::-1]).mean(axis=1)
 plan=Plan();ember(plan)
 for n,m,r in [(1327,1327,16.),(1328,1328,10.),(1329,1329,6.1),(1330,1331,3.8),(1332,1333,2.),(1334,1476,0.)]:
  t='P19_Petal_%04d'%n
  ref=save(t,paint(color,blur(a,r)))
  keys=[]
  for k in range(n,m+1):
   x,y=centers[k-1327]-point*.5
   keys.append(anchored(k,(x,y),factor=.5))
  plan.place(t,ref,14.5,keys)
 plan.finish('petal')
def rim():
 # The borders are outside the illustration. Recover only their gradients
 # through a 48 x 44 irradiance grid per side, independently adjustable.
 bank=np.load(QA/'rim_samples.npz')['a'].astype(U);plan=Plan()
 knots=[1327,1337,1353,1376,1399,1420,1441,1460,1476]
 for side,y in enumerate([0,948]):
  for i,n in enumerate(knots):
   p=bank[max(0,n-1329):n-1327+3,44*side:44*(side+1)].mean(axis=0)
   profile=cv.GaussianBlur(p,(5,1),.65)
   edge=up(profile,(1920,132))
   edge=np.maximum(7.,edge)
   tag='P30_%s_%04d'%(['Top','Foot'][side],n)
   ref=save(tag,u8(edge))
   frames=[key(n,0,y)]
   if i:frames.insert(0,key(knots[i-1],0,y,a=0.))
   if i+1<len(knots):frames.append(key(knots[i+1],0,y))
   plan.place(tag,ref,29+i*.02,frames)
 plan.finish('rim')
if __name__=='__main__':
 petal();rim()
