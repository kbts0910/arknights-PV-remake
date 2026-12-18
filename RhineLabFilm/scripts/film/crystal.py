"""Originium sample. Faceted, banked crystals spin around their long axes."""
section('04.1    Originium / fracture')
ore=group('Sample',1380,550,0,bench)
for f,angle,x,tilt in [(3672,-49,1380,-2.1),(3710,-13,1379,-2.21),(3758,43,1382,-.44),(3810,91,1387,.51)]:
 rot(ore,f,-1.32,angle,tilt)
 shift(ore,f,x,550)
# Front of the white sweep measured on the source clock. Its speed picks
# up as it reaches the centre of the crystal. The leaked image behind it
# is the same rotating geometry seen at a much lower optical density.
expose=[(3675,162),(3678,228),(3683,269),(3686,303),(3688,331),(3690,370),
        (3692,413),(3694,469),(3696,537),(3698,631),(3701,803),(3704,957)]
def sweep_edge(t):
 return variable(t,[(f,1-(v+8)/1080) for f,v in expose],'Scan • height',-1178,-708)
def scan_ore(m,chip=False):
 t=m.node_tree
 co=node(t,'TexCoord',-1218,-455).outputs['Window']
 ty=sep(t,co,1,-953,-444)
 gate=sweep_edge(t)
 top=mathnode(t,'SUBTRACT',ty,gate,-729,-462)
 under=mathnode(t,'ADD',top,.079,-718,-801)
 value0=mixlist(t,under,[(0,0),(.076,.036),(.079,.079),(.084,.946),(.088,1)],-483,-852)
 brightness=mixlist(t,top,[(0,.032),(.004,.466),(.008,.969),(.011,.319),(.016,.085),(.033,0)],-244,-551)
 col0=t.nodes['Emission'].inputs[0]
 old=col0.links[0].from_socket if col0.links else tuple(col0.default_value)
 wire(t,mix(t,brightness,old,(3.4,3.12,1.77,1),172,-100),col0)
 if chip:
  lighting(m,t,value0);return m
 # Reflect the thin fissures of a second, smaller crystal scale.
 mco=node(t,'TexCoord',-2160,824).outputs['Generated']
 scale=node(t,'VectorMath',-1875,743);scale.operation='MULTIPLY';scale.inputs[1].default_value=(2,5.9,2)
 wire(t,mco,scale.inputs[0])
 crack=node(t,'TexVoronoi',-1582,821);crack.feature='DISTANCE_TO_EDGE'
 crack.inputs['Scale'].default_value=2.64;wire(t,scale.outputs[0],crack.inputs[0])
 detail=mixlist(t,crack.outputs['Distance'],[(0,.378),(.004,.232),(.01,.085),(.023,0)],-1249,678)
 flecks=node(t,'TexNoise',-1588,1283);flecks.inputs['Scale'].default_value=2.7;flecks.inputs['Detail'].default_value=3.6;wire(t,scale.outputs[0],flecks.inputs[0])
 scatter=mixlist(t,flecks.outputs[0],[(.41,0),(.593,.705),(.83,1)],-1200,1171)
 glaze=mathnode(t,'MULTIPLY',detail,scatter,-696,749)
 side=sep(t,co,0,-931,1146)
 rim=mixlist(t,side,[(.639,.255),(.657,.037),(.695,.001),(.728,.16),(.75,.931),(.776,.987)],-709,1125)
 glint=mixlist(t,flecks.outputs[0],[(.422,0),(.568,.002),(.621,.213),(.668,.889),(.741,.986)],-694,1617)
 sheen=mathnode(t,'MULTIPLY',rim,glint,-360,1021)
 silver=mathnode(t,'ADD',sheen,glaze,-67,905,True)
 refl=mix(t,silver,col0.links[0].from_socket,col('fffaf6'),392,514)
 wire(t,refl,col0)
 lighting(m,t,value0);return m
materials=[scan_ore(cap_shader('Cleavage','obsidian')),
 scan_ore(cap_shader('Layered basalt','obsidian',.669,'493e36')),
 scan_ore(cap_shader('Fracture','obsidian',.841,'837f77')),
 scan_ore(cap_shader('Quartz fleck','steel',.806,'604c45'))]
loose=[scan_ore(cap_shader('Volcanic glass','obsidian',.963,'5b4845'),True),scan_ore(cap_shader('Dichroic edge','steel',.85,'7b6c6a'),True)]
def shard(name,p,x,y,z,h,rx,rz,tilt,bank,twist,detail,major=False):
 verts=[];faces_=[];n=detail
 # Irregular facets cleave the two pyramidal tips in long axial planes.
 for j,(level,w) in enumerate([(-.5,.001),(-.199,.57),(-.038,1),(.135,.83),(.334,.34),(.5,.001)]):
  offset=randomizer.uniform(-.216,.216)
  for k in range(n):
   a=k*tau/n+offset
   radius=w*randomizer.uniform(.76,1.184)
   yy=level+randomizer.uniform(-.069,.069)*w
   verts.append((cos(a)*rx*radius,h*yy,rz*radius*sin(a)))
 for j in range(5):
  for k in range(n):
   q=(k+1)%n;a=j*n+k;d=j*n+q
   faces_.extend([(a,d+n,d),(a,a+n,d+n)])
 chips=name.startswith('Fission')
 slots=loose if chips else materials
 crystal=mesh(name,verts,faces_,slots[0],p,(x,-y,z))
 for m in slots[1:]:crystal.data.materials.append(m)
 for face in crystal.data.polygons:
  dice=randomizer.random()
  if chips:face.material_index=int(dice>.971)
  else:face.material_index=3 if (not major and dice>.977) else (2 if dice>.856 else (1 if dice>.561 else 0))
 crystal.rotation_euler=(radians(bank),radians(twist),radians(tilt))
 return crystal
shard('Originium • spine',ore,0,0,0,636,112,117,0,0,0,8,True)
for i in range(26):
 a=i*2.399
 x0,z0=cos(a),sin(a)
 h=randomizer.uniform(113,281);y=randomizer.uniform(-1,1)*(215-.49*h);d=randomizer.uniform(63,92)-abs(y)*.304
 radius=randomizer.uniform(17,45)
 shard('Originium • cluster',ore,d*x0,y,d*z0,h,radius,radius*1.12,randomizer.uniform(-16,16),randomizer.uniform(-15,15),randomizer.uniform(-54,95),randomizer.randrange(4,7))
# Thin faces over the body break the specular into narrow angular catches.
for j in range(70):
 a=j*2.399;yy=randomizer.uniform(-234,227);d=(1-abs(yy)/345)*randomizer.uniform(88,116)
 q=shard('Flake',ore,d*cos(a),yy,d*sin(a),randomizer.uniform(31,123),randomizer.uniform(5,21),randomizer.uniform(4,19),randomizer.uniform(-34,34),randomizer.uniform(-35,35),randomizer.uniform(-32,64),4)
# Long inclusions anchored just below the surface, distinct from chips
# that can cross the outline. The lower one comes around to the front.
shard('Basal fault',ore,-88,152,32,156,29,33,25,2,17,5)
shard('Axial fault',ore,41,-155,-16,184,31,24,-13,9,-18,5)
shard('Blade',ore,-63,-83,16,225,33,34,-18,13,34,5)
shard('Fluted rod',ore,4,-42,92,212,21,23,9,-4,-43,6)
shadow=group('Warm shadows • ground glass',0,0,0,back)
poly('Cast shadow',[(1420,276),(1472,412),(1543,563),(1512,660),(1430,910),(1370,798),(1319,587),(1338,467)],
     glass('735726',[(3676,0),(3691,.038),(3694,.084),(3700,.15)]),2,shadow)
# Projected centres and banking at the extrema of each orbit. Compensate
# for the pinhole projection at the chosen depth. Spin remains in 3D.
fractures=group('Detached splinters',0,0,0,bench)
chip_tracks=[
(78,26,1.83,[(3673,1285,269,-15,-17),(3686,1335,268,0,-10),(3703,1399,263,20,-11),(3716,1432,260,23,-10),(3729,1466,257,30,-9),(3740,1485,254,54,-6),(3754,1499,252,83,0),(3767,1504,253,110,2),(3780,1498,253,136,7),(3799,1477,251,164,16)]),
(63,19,-1.15,[(3673,1474,252,-12,3),(3686,1438,254,-23,-1),(3700,1397,262,-23,-11),(3716,1346,271,-35,-21),(3729,1311,282,-55,-26),(3740,1291,289,-71,-27),(3754,1274,298,-99,-26),(3767,1272,305,-122,-22),(3780,1277,307,-144,-21),(3799,1303,307,-165,-17)]),
(36,14,1.89,[(3686,1301,296,-73,28),(3696,1291,297,-36,24),(3716,1276,299,4,16),(3729,1270,299,36,0),(3740,1267,300,91,-13),(3767,1272,305,129,-20),(3805,1324,308,139,10)]),
(50,12,-1.09,[(3686,1291,365,-47,6),(3696,1280,360,-36,3),(3716,1301,359,-27,6),(3740,1345,356,-84,12),(3780,1427,349,-69,2),(3801,1488,342,-29,-11)]),
(41,10,1.45,[(3688,1484,350,-124,6),(3696,1495,350,-120,3),(3716,1518,349,-82,-2),(3729,1543,351,-51,-3),(3740,1562,351,-17,-6),(3754,1582,352,23,-6),(3767,1587,353,71,-5),(3780,1573,354,102,-6),(3794,1538,357,162,-6),(3809,1482,361,212,-5)]),
(41,14,-1.97,[(3688,1463,403,84,-32),(3704,1489,402,101,-43),(3716,1500,402,102,-42),(3729,1506,401,115,-23),(3740,1511,403,112,-15),(3754,1512,400,85,17),(3767,1510,398,66,34),(3780,1505,398,59,43),(3794,1492,398,25,41)]),
(42,16,1.59,[(3696,1183,419,-78,-35),(3716,1195,421,-99,3),(3729,1209,419,-130,26),(3740,1223,420,-135,41),(3754,1247,419,-136,45),(3767,1276,419,-146,42),(3787,1324,418,-171,16),(3807,1380,419,-191,-3)]),
(43,14,-1.95,[(3696,1555,458,144,-13),(3716,1539,458,137,-18),(3729,1521,459,118,-16),(3740,1506,460,104,-17),(3767,1481,462,81,2),(3794,1459,472,21,-58)]),
(52,18,-2.18,[(3694,1273,460,137,68),(3707,1251,470,108,67),(3716,1234,472,82,75),(3729,1233,474,38,66),(3740,1252,477,2,44),(3767,1333,482,-94,11),(3795,1440,482,-136,-10)]),
(55,14,1.5,[(3696,1551,496,99,7),(3704,1570,484,72,31),(3716,1589,484,24,37),(3729,1593,494,-29,43),(3740,1599,491,-54,44),(3754,1603,489,-71,39),(3767,1602,485,-81,38),(3780,1593,478,-91,13),(3794,1562,474,-97,-59)]),
(28,7,2,[(3696,1235,574,91,3),(3716,1238,576,117,9),(3731,1249,578,123,21),(3754,1275,575,148,25),(3794,1349,575,158,2)]),
(23,8,1.53,[(3696,1221,609,-5,58),(3716,1217,609,-43,49),(3732,1222,608,-99,45),(3754,1238,604,-129,42),(3767,1254,605,-151,39),(3794,1315,599,-171,12)]),
(24,9,-1.83,[(3704,1320,628,-77,69),(3731,1265,619,-42,64),(3746,1237,618,-21,62),(3767,1185,617,4,51),(3794,1167,615,67,4)]),
(88,26,2.2,[(3704,1326,691,-139,20),(3731,1294,692,-76,9),(3745,1268,693,-32,6),(3754,1257,694,5,2),(3767,1247,695,55,1),(3780,1252,698,90,-1),(3794,1286,702,102,0),(3809,1334,704,186,5)]),
(68,18,2.01,[(3704,1448,633,-47,-2),(3731,1379,635,-77,15),(3767,1278,644,-82,20),(3794,1231,647,-11,25)]),
(23,12,-2,[(3702,1290,702,90,18),(3716,1239,705,60,54),(3729,1212,710,17,19),(3740,1219,714,-60,21),(3767,1309,714,-87,33),(3794,1369,708,-118,3)]),
(41,16,-1.23,[(3704,1522,704,-10,32),(3716,1541,710,17,34),(3729,1526,715,57,36),(3754,1495,726,101,27),(3775,1470,733,126,9),(3794,1457,785,154,12)]),
(33,12,-1.72,[(3704,1555,737,102,-26),(3716,1551,735,78,-19),(3729,1541,739,43,-15),(3740,1530,734,8,10),(3767,1500,733,-49,15),(3794,1449,701,-91,25)]),
(42,17,1.43,[(3704,1523,760,-31,-9),(3716,1522,763,1,-20),(3729,1519,768,40,-31),(3740,1514,770,79,-34),(3767,1486,781,93,-5),(3794,1430,803,127,16)]),
(85,30,1.08,[(3704,1422,733,-141,33),(3729,1449,737,-91,30),(3740,1476,738,-77,17),(3754,1488,742,-47,21),(3767,1489,742,4,30),(3780,1498,737,56,32),(3794,1516,729,121,39)]),
(81,26,-1.53,[(3704,1393,684,122,40),(3729,1444,688,87,25),(3740,1493,691,65,25),(3754,1510,698,41,25),(3767,1519,692,0,11),(3780,1519,684,-20,-2),(3794,1490,680,-68,-26)]),
(63,14,-2.03,[(3704,1419,790,-107,-5),(3729,1451,778,-73,0),(3740,1486,779,-64,14),(3754,1505,783,-33,7),(3767,1495,796,-2,17),(3780,1482,790,31,25),(3794,1452,781,48,-14)]),
(33,6,1.72,[(3704,1422,800,56,-10),(3716,1441,801,27,-5),(3729,1451,803,-19,-7),(3740,1459,808,-61,2),(3754,1442,810,-84,6),(3767,1408,810,-119,9),(3794,1341,804,-124,15)])
]
for i,(h,w,speed,route) in enumerate(chip_tracks):
 o=shard('Fission • %02d'%i,fractures,0,0,0,h,w*.645,w*.478,0,0,0,5)
 sh=poly('Projection • %02d'%i,[(0,-h*.52),(w*.45,-h*.21),(w*.5,h*.064),(-w*.064,h*.53),(-w*.48,h*.064)],
         glass('856432',[(f,max(0,min(.159,(v-route[0][2]+1)/311))) for f,v in expose]),4,shadow)
 for f,x,y,z,bank in route:
  shift(o,f,x-(x-960)*z/film_lens,y-(y-540)*z/film_lens,z)
  rot(o,f,6*sin((f-3680)*.037+i),speed*(f-3722)+11*i,-bank)
  shift(sh,f,x+30+z*.071,y+43+z*.067)
  rot(sh,f,0,0,-bank)
visibility(ore,(3674,3810));visibility(fractures,(3674,3810))
visibility(shadow,(3675,3810))
light=group('Power',1386,481,89,bench)
radial('Scatter',light,0,0,215,215,'ff9f29','e68325',.299,.388,3)
radial('Light core',light,0,0,127,127,'ffe6bb','ffb263',.372,.504,4)
stroke('Amber diamond',[(0,-31),(29,0),(0,31),(-29,0)],glass('ffb02e',.863),12.2,7,light,True)
stroke('White diamond',[(0,-30),(28,0),(0,30),(-28,0)],'fffefa',8.2,23,light,True)
for f in range(3693,3814,5):
 shift(light,f,1377+1.2*sin((f-3709)*.052),481+1.3*sin(f*.053))
 size(light,f,.984+.021*sin((f-3697)*.386))
# One bright inclusion passes behind the engraved diamond; reflected
# facets catch and drop out as the direction of the prism changes.
fire=group('Suspended fire',0,0,12,light)
for x,y,z in [(-21,-4,1),(-13,0,3),(-6,4,6),(3,-1,7),(6,9,5)]:
 prism=poly('Amber flash',[(x-4,y+4),(x+5,y-10),(x+1,y+13)],glass('ffe3af',.626),z,fire)
for f,x,y,a in [(3694,-17,4,-26),(3705,-2,-1,-21),(3718,11,0,3),(3732,8,4,34),(3751,15,-8,72),(3767,11,-16,104),(3793,-5,-9,151),(3805,-23,-3,184)]:
 shift(fire,f,x,y);rot(fire,f,0,0,a)
glow=group('Twin image',0,0,24,light)
stroke('Light through a fault',[(-21,-11),(-2,-31),(9,-21)],glass('fff8e9',[(3694,.17),(3721,.294),(3752,.081),(3767,.776),(3784,.596),(3805,.14)]),3.04,1,glow)
for f,x,y in [(3694,-4,2),(3731,3,3),(3750,7,0),(3767,6,-8),(3792,1,-5),(3804,-4,-3)]:shift(glow,f,x,y)
visibility(light,(3694,3810))
section('04.2    Originium Arts / annotations')
black0='09100f'
sig=mounted('Study / title',1357,537,4,front,-.21)
text('ORIGINIUM',0,0,421,50.3,black0,2,sig,'Bold')
text('ARTS',319,60,114,29.8,black0,2,sig,'Bold')
for f,x in [(3672,1932),(3675,1692),(3680,1496),(3684,1408),(3688,1372),(3692,1351),(3700,1348),(3740,1350),(3810,1358)]:shift(sig,f,x+2,537-.024*(f-3704))
for o in sig.children:
 if o.name.startswith('ARTS'):life(o,3689)
panel=mounted('Refractor',1394,486,1,front,-1.22)
opalb(0,0,326,198,glass('ffffff',.458),0,panel,0)
growth(panel,3689,10)
readout=group('Analysis / slide',1356,596,7,front)
life(border('Analysis',0,0,289,13,black0,2,0,readout),3680)
growth(readout,3680,8,'x')
bar=plate('Analysis',0,0,289,13,glass('141411',.714),1,readout)
for f,k in [(3680,.507),(3684,.498),(3689,.475),(3705,.523),(3755,.548),(3810,.52)]:size(bar,f,k,1,1)
life(bar,3680)

for j in range(6):
 x=1436+j*26;w=13
 mark=plate('Stage',x,650,w,w,glass('1a1818',.521),2,front) if j<2 else border('Stage',0,0,w,w,glass('262422',.652),1.8,2,front)
 for f,k in [(3690,.01),(3694,.48),(3696,.675),(3700,.95),(3703,1)]:
  size(mark,f,k,k,1)
  shift(mark,f,1458+(x-1458)*k,610+40*k)
 life(mark,3691)
abstract(front,891,540,82,3698)
hatch=group('Stripe field',1072,377,1,back)
stripefill('Sample size',0,0,82,87,hatch,1,glass('343337',.805),15,.414)
growth(hatch,3690,10)
warning=mounted('Barcode',1056,408,0,back,1.9)
opalb(0,0,475,87,glass('f49c26',.49),1,warning)
stripefill('Study',41,18,113,50,warning,2,glass('ffffff',.8),34,.556)
poly('Study',[(154,68),(205,18),(344,18),(344,68)],glass('ffffff',.827),3,warning)
growth(warning,3701,10)
chart=stroke('Pointer',[(1331,568),(1153,727),(900,713)],'171414',2.1,6,front)
endpoint(chart,26,3706);life(chart,3706)
life(disc('Point',1331,568,6.1,'121211',8,front),3706)
mark=mounted('Label',896,694,5,front,-2.63)
text('PRINCIPLES & APPLICATION',0,0,256,13.4,'151714',1,mark,'DemiBold',at=(3726,3741))
