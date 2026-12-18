"""Separate nearby silhouettes, the passing rectangular light and the lower approach."""
from street import *
PILGRIMS={
 'Post':({k:[x,y,1.] for k,(x,y) in PILLAR.items() if k<=4090},
         [-83,69,-64,17,-23,-17,48,-13,79,25,68,113,114,449,128,834,-178,824,-112,372]),
 'LampGuard':({4081:[1652,306,1.1],4084:[1280,389,1.06],4088:[831,466,1.],4091:[495,507,.946],
          4094:[171,549,.893],4096:[-32,654,.836]},
         [-56,49,-29,-9,16,-17,47,36,46,97,76,121,86,441,-99,453,-78,206]),
 'Gathering':({4081:[1798,254,1.14],4084:[1430,329,1.05],4088:[981,401,1.],
          4092:[552,482,.94],4095:[199,565,.89],4097:[-23,702,.84],4099:[-254,754,.8]},
         [-107,3,44,-29,108,55,81,99,103,181,121,497,-151,489,-132,161]),
 'Traveller':({4081:[2063,253,1.17],4084:[1660,329,1.09],4088:[1185,392,1.],
          4092:[715,517,.93],4095:[363,577,.89],4098:[-12,698,.86],4100:[-235,816,.82]},
         [-151,278,-125,95,-50,27,-10,-11,36,-23,82,9,86,74,145,123,157,463,-189,470]),
 'Distant':({4084:[1948,435,1.064],4088:[1450,491,1.],4092:[937,555,.943],
          4095:[564,626,.87],4098:[216,697,.865],4100:[-17,778,.827]},
         [-92,116,-61,41,1,-12,70,18,102,96,113,371,-102,414]),
 'Hood':({4085:[2108,336,1.13],4087:[1817,382,1.035],4088:[1682,417,1.],4090:[1414,460,.96],
          4092:[1171,503,.93],4094:[923,551,.911],4096:[638,607,.886],4099:[268,695,.82],
          4101:[-7,817,.78]},
         [-182,258,-106,75,-71,2,3,-22,70,1,76,83,132,153,157,478,-199,480]),
 'Shadow':({4088:[1982,369,1.06],4090:[1684,439,1.027],4093:[1264,510,.97],4095:[1045,574,.94],
            4097:[821,697,.904],4099:[592,808,.861]},
         [-132,149,-93,26,-13,-29,84,7,107,84,167,268,192,485,-199,499]),
 'Sentinel':({4092:[2044,457,1.03],4093:[1889,498,1.01],4094:[1723,522,1.],
          4095:[1577,549,.98],4096:[1411,584,.974],4098:[1123,644,.939],4099:[961,665,.921],
          4100:[822,691,.91],4101:[670,703,.903],4103:[417,838,.878]},
         [-107,51,-68,-33,24,-41,47,-14,121,35,80,78,79,142,147,191,163,414,-151,440,-126,158,-65,118]),
 'Passing':({4091:[2144,304,1.035],4093:[1981,344,1.015],4095:[1915,485,.976],4097:[1838,601,.94],
         4099:[1779,688,.902],4100:[1603,729,.887],4101:[1437,801,.866],4103:[1257,876,.846]},
         [-160,133,-77,-42,56,-49,116,7,198,132,239,503,-220,507])}
def walkers(n):
 for name,(keys,points) in PILGRIMS.items():
  if n<min(keys) or n>max(keys):continue
  v=track(n,keys)
  yield name,np.float32(points).reshape(-1,2)*v[2]+v[:2]
def wheel(n):
 # A separate shadow runs diagonally across the bottom of the frame.
 if n<4110:return None
 key={4110:[1615,793,450],4111:[1428,721,489],4112:[1272,644,608],4113:[967,568,749]}
 x,y,w=track(n,key)
 return np.float32([[x-w,y+256],[x-w*.47,y+79],[x-125,y+15],[x+10,y-13],[x+158,y+16],[x+w*.66,y+158],[x+w,y+236],[x+w,930],[x-w,930]])
def small_lamp(n):
 if n>4084:return None
 return track(n,{4081:[711,782],4082:[608,799],4083:[512,818],4084:[405,841]})
def lamps(n):
 if n<=4084:yield 'LeftLamp',small_lamp(n)
 if n<=4090:yield 'CrossLamp',np.float32(LIGHT[n])
def dim_lamps(st,n,end,pic):
 p=pic.copy()
 for name,centre in lamps(n):
  x,y=centre
  l,t=max(0,round(x-134)),max(0,round(y-105))
  r,b=min(1920,round(x+134)),min(816,round(y+105))
  if l>=r or t>=b:continue
  xx=np.arange(l,r)[None,:].astype('float32')-x
  yy=np.arange(t,b)[:,None].astype('float32')-y
  radius=(xx/94.)**2+((yy+.168*xx)/72.)**2
  gate=fade(radius,1.7,.22)
  src=p[t:b,l:r]
  blank=diffuse(src,1-gate,(8.,4.,1.8),5)
  blank=u8(src*(1.-gate[:,:,None])+blank*gate[:,:,None])
  strip=mattecut(src,blank,1.,2.,.002)
  stamp(st,'Street'+name+'_'+str(n),strip,84,n,end,l,t)
  p[t:b,l:r]=blank
 return p
def streetfront(st,n,end,pic):
 plate=dim_lamps(st,n,end,pic)
 people=list(walkers(n))
 front=wheel(n)
 if not people and front is None:return plate
 # Affinity to a passing shadow is estimated only inside the projected
 # silhouettes. Illuminate their hidden backs with the adjacent facade.
 actor=np.zeros((816,1920),'uint8')
 for name,pts in people:c.fillPoly(actor,[np.int32(pts)],255,c.LINE_AA)
 if front is not None:c.fillPoly(actor,[np.int32(front)],255,c.LINE_AA)
 left,top,right,bottom=bbox(actor,76)
 sl=np.s_[top:bottom,left:right]
 if top>=bottom or left>=right:return plate
 p=plate[sl].copy()
 support=blur(actor[sl].astype('float32')/255.,14.8)
 dark=fade(p[:,:,2].astype('float32'),202.,107.)
 gate=support*(.31+.69*dark)
 confidence=(1.-gate)**3
 facade=diffuse(p,confidence,(20.,9.,4.,1.1),8)
 # Inlay a modest red bounce below dense groups and leave the moving
 # vignette at the left/right edges of the lens.
 xx=np.arange(left,right,dtype='float32')[None,:]
 leaf=fade(np.minimum(xx,1920.-xx),-110.,185.)
 warm=leaf*gate
 extended=facade.astype('float32')
 extended[:,:,2]=np.maximum(extended[:,:,2],warm*(153. if n<4090 else 187.))
 extended[:,:,1]=np.maximum(extended[:,:,1],warm*46.)
 extended[:,:,0]=np.maximum(extended[:,:,0],warm*41.)
 under=u8(p*(1.-gate[:,:,None])+extended*gate[:,:,None])
 paint=mattecut(p,under,1.,3.,.006)
 group=Cuts(st,n,end,paint,'Street',(left,top))
 if front is not None:group.cut('Approach',81)
 else:
  order=['Sentinel','Post','LampGuard','Hood','Traveller','Gathering','Passing','Distant','Shadow']
  for tag,pts in sorted(people,key=lambda item:order.index(item[0])):
   group.cut(tag,79-order.index(tag),pts,12.)
  group.cut('Feet',64)
 plate[sl]=under
 return plate
