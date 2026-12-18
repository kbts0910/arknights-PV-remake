"""Section directory. Plate, tracks, words and cursor are live objects."""
run('film/badges.py')
tag(1489,'Roll-in');tag(1516,'Locate');tag(1559,'Sections')
s['view_frame']=1757
shutter(.21)
section('01    Datalink')
plate('Oscilloscope',0,0,1920,1080,tex('Grid field','surfaces/parchment.png'),-180)
grid=group('Contact sheet',960,540,-161)
pale=glass('ffffff',[(1489,.12),(1502,.196),(1735,.179),(1817,.168)])
lines=[]
for j in range(-25,26):
 q=(j+.5)*89.25
 lines.extend([[(q,-2100),(q,2100)],[(-2400,q),(2400,q)]])
strokes('Square pitch / lines',lines,pale,2.32,0,grid,detail=0)
fade=glass('ffffff',.47)
logo('Company watermark',944,-587,654,fade,7,grid,thick=29)
text('R H I N E   L A B',640,-350,555,28,fade,7,grid,'Bold',tracking=13)
for x,y in [(812,106),(-423,-308),(-238,392)]:
 for j in (0,1):
  light=glass('ffffff',.18 if j==0 else .44)
  tile('Glimmer',x,y,202 if not j else 104,1.32 if not j else 2.1,light,4,grid)
  tile('Glimmer',x,y,1.32 if not j else 2.1,202 if not j else 104,light,4,grid)
stage=group('Camera compensation',960,559,0)
section('02    Search command')
home=tile('X hair',0,0,12,12,'0b0909',1,stage)
for i in [-1,1]:
 for j in [-1,1]:
  a=tile('Diagonal',0,0,1,1.65,'3c3b39',-4,stage);a.rotation_euler.z=atan2(j,i)
  for f in [1535,1538,1541,1545,1549,1555,1570]:
   d=169*sqrt(2)+0
   L=sample(f,[(1535,.1),(1538,33),(1541,122),(1545,237),(1549,432),(1555,616),(1570,777)])
   t=(d+L*.5)/sqrt(2)
   key(a,'scale',f,(L,1,1));key(a,'location',f,(i*t,j*t,-4))
central=group('Components control',p=stage)
tile('White keyline',0,0,341,341,'f4f3f1',2,central)
tile('Control',0,0,332,332,grunge(0),3,central)
badge('CMPT',-136,-84,271,'ffffff',6,central)
search=group('Search',-156,-350,1,stage)
plate('State',-16,5,16,14,black,0,search)
border('Search stroke',0,0,125,25,black,1.36,1,search)
text('SEARCHING',18,7.5,84,10.5,black,2,search,'Bold')
visibility(search,(1493,1817))
for f in range(1493,1511):
 shift(search,f,lerp(-389,-156,1-exp(-.36*(f-1493))),-350)
section('03    Tiles')
bg=[
 ('DEF',-695,-134,183,183,0,1522),('HRI',-453,-99,160,161,0,1518),
 ('ENG',-582,153,185,186,4,1516),('STRU',385,-146,185,185,-3,1519),
 ('NRG',435,103,184,184,0,1515),('SCIEN',758,-132,223,135,0,1523),
 ('ECO',667,196,163,164,0,1525)]
for code,x,y,w,h,angle,start in bg:
 base=group('Plate • '+code,x,y,-16,stage)
 a=[(start-1,0),(start,.18),(start+2,.63),(start+5,.9),(start+10,1)]
 if code in ('ECO','ENG','STRU'):
  mat=grunge({'ECO':3,'ENG':2,'STRU':1}[code],a)
  tile('Archive paper',0,0,w,h,mat,0,base)
  if code=='STRU':tile('Gesso',0,0,w+1,101,glass('fcfaf7',a),1,base)
 else:
  tile('Halo',8,-8,w,h,glass('ffffff',[(j,q*.21) for j,q in a]),0,base)
  tile('Milk',0,0,w,h,glass('ffffff',[(j,q*.415) for j,q in a]),1,base)
  if code!='SCIEN':tile('Key',0,0,77,77,glass('b7b7b0',[(j,q*.45) for j,q in a]),2,base)
 for f in range(start-1,start+19):
  z=max(0,f-start)
  factor=1+1.22*exp(-.226*z)
  size(base,f,factor,factor,1)
  rot(base,f,z=angle+(13 if code=='ENG' else 18 if code=='STRU' else 0)*exp(-.19*z))
section('04    Station words / strobing lockups')
for j,(code,x,y,w,a) in enumerate([
 ('ORIG',577,-13,215,0),('BSN',-359,6,168,0),('ECO',668,189,123,0),('DEF',-696,-137,114,0),
 ('SCIEN',759,-144,172,0),('HRI',-460,-106,90,0),('STRU',385,-153,147,-3),('ENG',-582,152,158,4),('NRG',439,98,125,0)]):
 start=1559+j*11
 q=group('Letters • '+code,x,y,20,stage);q.rotation_euler.z=radians(a)
 h=w*codes[code][2]/codes[code][1]
 ink='fffefd' if code in ('ENG','ECO') else '030303'
 badge(code,-w/2,-h/2,w,ink,1,q)
 visibility(q,(start,start),(start+4,start+4),(start+6,start+6),(start+8,hi))
 for f in range(start,start+23):size(q,f,1+1.03*exp(-.171*(f-start)))
 tag(start,code)
section('05    Cursors')
def cursor(x,y,d,frame,c='373b36',length=37):
 a=group('Lookup highlight',x,y,6,stage)
 m=glass(c,[(frame,0),(frame+3,.91),(frame+length-12,.61),(frame+length,0)]) if length else paint(c)
 tile('Index',0,0,d,d,m,0,a);tile('Locator',0,0,d*.35,d*.35,glass('edf0e7',.64 if not length else [(frame,0),(frame+4,.57),(frame+length,0)]),1,a)
 for f,v in [(frame,.31),(frame+4,1.5),(frame+12,1),(frame+length-5 if length else hi,.93)]:size(a,f,v)
 if not length:visibility(a,(frame,hi))
cursor(-283,-29,62,1527,'f17200',0)
for f,x,y,w in [(1519,-496,314,33),(1525,638,-471,26),(1534,-718,69,23),(1546,-359,-388,32),(1559,227,356,57),(1575,426,186,27),(1599,-338,-304,34),(1621,465,-505,32),(1633,-723,-79,35),(1640,-24,551,50),(1649,-847,396,57),(1663,-420,292,55),(1684,333,-417,36),(1698,180,204,44),(1716,-607,71,26),(1727,295,-412,26),(1741,-192,418,73),(1754,-291,123,28),(1733,384,-325,36),(1781,-458,-367,31),(1795,257,89,27)]:
 cursor(x,y,w,f,length=33 if f<1750 else 44)
section('06    Entrance dynamics')
for f in [1489,1490,1491,1492,1493,1494,1495,1496,1497,1498,1499,1500,1502,1504,1509,1515,1524,1544,1600,1650,1700,1760,1817]:
 angle=sample(f,[(1489,65),(1490,57),(1491,47.1),(1492,37.6),(1493,28),(1494,21.9),(1495,16.9),(1496,12.7),(1497,9.7),(1498,7.6),(1499,6.2),(1500,5.1),(1502,3.4),(1504,2.1),(1509,.7),(1515,0)])
 width=sample(f,[(1489,473),(1490,466),(1491,456),(1492,445),(1493,434),(1494,439),(1495,420),(1497,399),(1500,385),(1504,370),(1509,359),(1515,357),(1544,352),(1600,348),(1650,344),(1700,338),(1760,332),(1817,325)])
 for ch in (grid,stage):
  rot(ch,f,z=angle)
  size(ch,f,width/332,width/332,1)
 shift(stage,f,960+sample(f,[(1489,13),(1492,18),(1494,11),(1497,5),(1504,0)]),559+sample(f,[(1489,0),(1492,10),(1494,14),(1497,5),(1504,0)]))
 key(r,'motion_blur_shutter',f,sample(f,[(1489,.55),(1494,.45),(1506,.27),(1545,.15),(1558,.035),(1668,.04),(1672,.15)]))
