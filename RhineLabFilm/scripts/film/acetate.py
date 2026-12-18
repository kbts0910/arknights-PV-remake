"""Optics for the drive and follower. All surfaces are turned profiles.
The light from the table is transmitted through each layer separately.
No footage, screen-space grid, or recorded environment maps are used.
"""
def illumination(t,unit,heading,width,keys,x,y):
 # In the camera's horizontal plane the source is fixed. Its apparent
 # position moves across the plastic as the carrier turns under it.
 vec=node(t,'VectorMath',x,y);vec.operation='DOT_PRODUCT'
 wire(t,unit,vec.inputs[0])
 for f in [1025,1088,*range(1091,1309,6),1309]:
  q=heading(f) if callable(heading) else heading
  angle=radians(q-track[f][3])
  key(vec.inputs[1],'default_value',f,(cos(angle),-sin(angle),0))
 d=mathnode(t,'MAXIMUM',vec.outputs[1],0,x+190,y)
 return mathnode(t,'MULTIPLY',mathnode(t,'POWER',d,width,x+370,y),variable(t,keys,'Intensity',x+380,y-201),x+558,y)
def roof(name,small=False):
 if night:return smoke_roof(name,small)
 m,t,out=shader(name,'96908b')
 v=node(t,'TexCoord',-2470,171).outputs['Generated']
 # Distances measured in local millimetres of the model, in its own plane.
 sub=node(t,'VectorMath',-2180,263);sub.operation='SUBTRACT'
 wire(t,v,sub.inputs[0]);sub.inputs[1].default_value=(.5,.5,0)
 mult=node(t,'VectorMath',-1950,257);mult.operation='MULTIPLY'
 wire(t,sub.outputs[0],mult.inputs[0]);mult.inputs[1].default_value=(2,2,0)
 norm=node(t,'VectorMath',-1740,270);norm.operation='LENGTH';wire(t,mult.outputs[0],norm.inputs[0])
 rho=norm.outputs[1]
 if small:
  face=[(0,'9a847f'),(.626,'8a7570'),(.641,'917572'),(.658,'8c7a76'),(.681,'786560'),(.71,'9a7670'),(.745,'8c6a65'),(.774,'724f4b'),(.797,'98716c'),(.824,'c4ada8'),(.86,'c2b6b2'),(.904,'d4ceca'),(.934,'dcd9d4'),(.966,'ece6e3'),(.987,'cec2bd'),(1,'817c7a')]
  high=[(0,'292327'),(.62,'52454a'),(.684,'533938'),(.8,'4d3433'),(.832,'484443'),(.91,'615852'),(.97,'76716e'),(1,'767170')]
 else:
  face=[(.0,'c4b8b5'),(.675,'c4bfbd'),(.682,'958781'),(.699,'d1d3d0'),(.715,'c4bbb5'),(.722,'9e948f'),(.735,'c9c4c1'),(.762,'c5bfba'),(.833,'cdc6c0'),(.858,'bab5b0'),(.878,'c1bcb9'),(.9,'a49e9a'),(.919,'97918d'),(.947,'a29a97'),(.957,'9e9595'),(.968,'908989'),(.989,'c4b7ae'),(1,'837a78')]
  high=[(0,'565255'),(.665,'6b6664'),(.693,'413e43'),(.732,'474448'),(.771,'565257'),(.874,'424144'),(.898,'454348'),(.954,'403d41'),(1,'545156')]
 a=mixlist(t,rho,face,-1380,660,'EASE')
 h=mixlist(t,rho,high,-1370,331,'EASE')
 angle=variable(t,exposure(0,1,.162 if not small else .122),'Table angle',-1357,868)
 base=mix(t,angle,a,h,-994,491)
 # A soft moving rectangular source and irregular bands in the moulding.
 c=node(t,'TexNoise',-2090,-288);wire(t,v,c.inputs[0])
 c.inputs['Scale'].default_value=3.73 if small else 4.43;c.inputs['Detail'].default_value=3.84;c.inputs['Roughness'].default_value=.42
 cloud=mixlist(t,c.outputs['Fac'],[(.21,.608),(.391,.296),(.534,.435),(.656,.501),(.85,.585)],-1681,-204)
 n=node(t,'VectorMath',-2090,-770);n.operation='DOT_PRODUCT';wire(t,v,n.inputs[0]);n.inputs[1].default_value=(5.43,6.14,.22)
 tr=variable(t,[(1025,1.8),(1088,1.8),(1112,2.79),(1140,3.653),(1213,5.86),(1310,8.77)],'Softbox travel',-1843,-919)
 wave=mathnode(t,'SINE',mathnode(t,'ADD',tr,n.outputs[1],-1627,-669),0,-1422,-689)
 glint=mathnode(t,'POWER',mathnode(t,'MAXIMUM',wave,0,-1215,-662),3.47,-1000,-664)
 q=mathnode(t,'MULTIPLY',glint,variable(t,exposure(.052,.071),'Fluence',-1073,-921),-758,-749)
 gain=mathnode(t,'ADD',cloud,.58,-932,-123)
 shade=node(t,'VectorMath',-561,97);shade.operation='SCALE'
 wire(t,base,shade.inputs[0]);wire(t,gain,shade.inputs['Scale'])
 unit=node(t,'VectorMath',-2790,1171);unit.operation='NORMALIZE';wire(t,mult.outputs[0],unit.inputs[0])
 axis=unit.outputs[0]
 opening=illumination(t,axis,(lambda f:sample(f,[(1088,-72),(1160,-68),(1240,-54),(1309,-41)])) if small else (lambda f:sample(f,[(1088,-20),(1160,-46),(1210,-37),(1306,-12)])),1.6 if small else 4.2,
  [(1088,.01),(1115,.168 if small else .044),(1140,.197 if small else .178),(1200,.182 if small else .13),(1296,.173 if small else .198)],-2283,1936)
 bottom=illumination(t,axis,109 if not small else 100,6.01 if not small else 3.5,
  [(1088,.069 if not small else .027),(1114,.147 if not small else .08),(1142,.119 if not small else .064),(1220,.158 if not small else .047),(1296,.129 if not small else .075)],-2283,1410)
 tint=mathnode(t,'ADD',opening,bottom,-1380,1785)
 lens=mathnode(t,'ADD',q,tint,-412,1550)
 # Fine refractive mottling rises as the moving light crosses the mould.
 d=node(t,'TexNoise',-2091,-1189);wire(t,v,d.inputs[0])
 d.inputs['Scale'].default_value=12.15;d.inputs['Detail'].default_value=1.2
 streak=mixlist(t,d.outputs['Fac'],[(.23,.004),(.43,.087),(.617,.007),(.834,.064)],-1632,-1189,'EASE')
 late=variable(t,[(1088,.391),(1116,.89),(1143,.24),(1188,.13)],'Hot edge',-1628,-1536)
 factor=mathnode(t,'MULTIPLY',streak,late,-1254,-1201)
 high=mathnode(t,'ADD',factor,lens,-135,281)
 wire(t,mix(t,high,shade.outputs[0],col('f4f2ee'),121,117),out)
 alpha=variable(t,exposure(.737 if small else .738,.551 if small else .443),'Optical depth',-405,-482)
 glare=illumination(t,axis,219 if small else 224,3.1,exposure(.068,.082 if small else .278),-2272,2590)
 lighting(m,t,mathnode(t,'ADD',alpha,glare,388,-511,True))
 return m
def amber_gate():
 if night:return tinted_insert("Crescent")
 # The coloured insert is printed on one end and grades towards the
 # unexposed end. The absorption follows the arc as the drum turns.
 m,t,out=shader('Amber / inside gate','9c4909')
 xyz=node(t,'TexCoord',-2390,102).outputs['Object']
 xy=node(t,'SeparateXYZ',-2181,140);wire(t,xyz,xy.inputs[0])
 east=mathnode(t,'MULTIPLY',xy.outputs[0],-1,-1944,65)
 theta=mathnode(t,'ARCTAN2',xy.outputs[1],east,-1723,203)
 unit=mathnode(t,'ADD',mathnode(t,'MULTIPLY',theta,-.508,-1524,200),.627,-1331,210,True)
 print_=mixlist(t,unit,[(0,'cc6208'),(.177,'be5806'),(.354,'ac4f06'),(.62,'8d3c04'),(.804,'662806'),(.92,'572308'),(1,'531f08')],-800,310,'EASE')
 early=mixlist(t,unit,[(0,'b67541'),(.46,'af7444'),(.841,'9e6543'),(1,'a56c43')],-803,851,'EASE')
 backed=variable(t,[(1089,0),(1102,.196),(1115,.666),(1135,.89),(1169,1)],'Exposure',-563,-49)
 tint=mix(t,backed,early,print_,-321,520)
 level=variable(t,[(1089,1),(1114,1.189),(1133,1.08),(1156,1.006),(1213,1),(1296,.979)],'Softbox',-496,-257)
 wire(t,tint,out);wire(t,level,t.nodes.get('Emission').inputs[1])
 return m
def warm(name,a,c,h,amount=1):
 if night:return tinted_insert(name)
 # The grazing ray sees a longer path through the amber core.
 m,t,out=shader(name,a)
 f=variable(t,exposure(0,1),'Elevation',-1218,508)
 n=node(t,'NewGeometry',-1497,16)
 nz=mathnode(t,'ABSOLUTE',sep(t,n.outputs['True Normal'],2,-1236,-47),0,-1035,-42)
 face=mix(t,nz,col(c),col(h),-701,107)
 v=node(t,'VectorMath',-1239,-438);v.operation='DOT_PRODUCT';wire(t,n.outputs['Normal'],v.inputs[0]);v.inputs[1].default_value=(.614,-.646,.1)
 if name=='Amber / winding':
  centre=node(t,'ObjectInfo',-2141,-497).outputs['Location']
  diff=node(t,'VectorMath',-1810,-496);diff.operation='SUBTRACT';wire(t,n.outputs['Position'],diff.inputs[0]);wire(t,centre,diff.inputs[1])
  unit=node(t,'VectorMath',-1517,-515);unit.operation='NORMALIZE';wire(t,diff.outputs[0],unit.inputs[0]);wire(t,unit.outputs[0],v.inputs[0])
  v.inputs[1].default_value=(.82,-.24,.0)
  gain=mathnode(t,'MULTIPLY',v.outputs[1],.497,-958,-408)
 else:gain=mathnode(t,'MULTIPLY',v.outputs[1],.21,-958,-408)
 q=mathnode(t,'ADD',gain,1.021,-670,-410)
 sh=node(t,'VectorMath',-405,-46);sh.operation='SCALE';wire(t,face,sh.inputs[0]);wire(t,q,sh.inputs['Scale'])
 wire(t,mix(t,f,col(a),sh.outputs[0],74,231),out)
 if amount!=1:lighting(m,t,variable(t,amount,'Adhesive'))
 return m
rim=graded('Turned silver','faf7f6','fffdfa',exposure(.738,.892))
wire_glass=graded('Cut edge','898384','faf3ee',exposure(.534,.774))
bevel=graded('Casting / bevel','afa7a3','504b4e',exposure(.648,.304))
shadow=graded('Polycarbonate / back','928985','363538',exposure(.44,.245))
lining=graded('Polycarbonate / backing','aca4a0','393638',exposure(.485,.244))
wall=graded('Polycarbonate / wall','7d7374','393639',exposure(.54,.328))
inner=graded('Bore / bevel','847b7d','4b474a',exposure(.72,.311))
rail=graded('Bore / collar','7b7275','565355',exposure(.828,.421))
haze_mat=graded('Soft reflection','fffbf6','fdf8f9',exposure(.117,.039))
frost_mat=graded('Edge scatter','eeeeed','fffafa',exposure(.407,.185))
gate=amber_gate()
leader=warm('Amber / supply','b37241','9f4a0d','c4661d')
leader_edge=warm('Amber / bevel','b47b4c','ab4e13','eb9148')
hub=warm('Amber / winding','a76e43','74330a','92400e')
stator=warm('Copper / coil','805249','c7510b','d96017')
core=graded('Shellac / carriage','7e4736','493537',exposure(.345,.505))
rib=graded('Grip / light','a99f9c','b1afac',exposure(.211,.081))
lower=graded('Return / clutch','928786','484649',exposure(.414,.436))
clear_band=graded('Clamp / clear resin','dbd0ca','625c5c',exposure(.145,.219))
def keyway(o):
 # The drive cover falls away into the slot under the tension line.
 for v in o.data.vertices:
  x,y,z=v.co;theta=atan2(y,x)*180/pi
  if theta>108.3 or theta<32:continue
  drop=smooth(theta,38,94)*smooth(108.3-theta,0,12)*smooth(hypot(x,y),245,322)*smooth(z,87,141)
  v.co.z-=36.51*drop
 return o
def mould(name,p,profile,m,closed=False,N=256):
 o=spin_mesh(name,profile,m,p,n=N,loop=closed,smooth=False)
 if p==primary:
  if max(q[1] for q in profile)>114:keyway(o)
  for v in o.data.vertices:
   x,y,z=v.co
   r0=hypot(x,y)
   if r0<326:continue
   angle=atan2(y,x)*180/pi
   if angle<0:angle+=360
   # The outer shoulder ends beneath the wire. File a shallow opening in
   # the left rim where the two registration prongs meet.
   di=smooth(r0,326,366)*smooth(angle,21,81)*smooth(angle,160,100)*smooth(z,16,116)
   fac=1-(.0275*di+.012*smooth(r0,332,366))
   if 178.1<angle<182.75:fac=min(fac,347./r0)
   v.co.x*=fac;v.co.y*=fac
 return o
section('04    Drive drum Ø 688.8')
# Upper light trap and tapered cover. The cover is translucent all the way
# through. At glancing angles its two lips compress into one silver contour.
mould('Drive / optical window',primary,[(364,131,1),(357.3,139,0),(344.39,149.28,0),(246.4,157.53,2),(241,153,2),(234,131,3),(228,118,3)],[roof('Glass / drive'),bevel,clear_band,graded('Bore / throat','b4b1ad','383336',exposure(.073,.402))])
mould('Drive / crown',primary,[(222,94,1),(221,128,2),(246,141),(334,136),(355.4,126,1),(356.5,104),(351,98,0),(239,92)],[lining,bevel,frost_mat],True)
mould('Drive / suspended flange',primary,[(209,40,1),(213,57,0),(249,66,0),(318,66,1),(356,63,1),(367,58,2),(372,44,0),(365,38,1),(322,27,1)],[shadow,lower,wall])
mould('Drive / base',primary,[(220,41),(224,18),(246,9,1),(320,4,1),(355,3,2),(356,9),(350,34)],[lining,clear_band,lower])
mould('Drive / inner barrel',primary,[(219,104,0),(212,103,1),(207.2,99.4,2),(210,98),(211,86,2),(211,56,1),(212,53),(215,42,1),(214.9,35),(226,21,0),(242,7)],[inner,rail,shadow])
mould('Drive / smooth lip',primary,[(353,59,0),(359,74,1),(359,97,1),(364.22,124,0),(364,132)],[lining,wall])
# Eccentric retainer and the curved aperture gate are not concentric.
ecc=group('Bore / floating collar',11.65,6.4,0,primary)
def bushing():
 if night:return graded("Floating bushing","","")
 m,t,out=shader('Collar / burnished slot','887e7a')
 v=node(t,'TexCoord',-1770,180).outputs['Generated']
 n=node(t,'VectorMath',-1410,203);n.operation='MULTIPLY';n.inputs[1].default_value=(2,2,0)
 wire(t,v,n.inputs[0]);d=node(t,'VectorMath',-1179,211);d.operation='DISTANCE';d.inputs[1].default_value=(1,1,0)
 wire(t,n.outputs[0],d.inputs[0])
 slot=mixlist(t,d.outputs['Value'],[(0,'665d60'),(.874,'786f71'),(.885,'787073'),(.92,'8d8585'),(.944,'72696b'),(.974,'74686c'),(.989,'897f7c'),(1,'6a6364')],-735,218,'EASE')
 w=variable(t,exposure(0,1),'Screening',-726,524)
 wire(t,mix(t,w,slot,col('4a4447')),out)
 lighting(m,t,variable(t,exposure(.976,.203),'Blocking'))
 return m
mould('Drive / eccentric baffle',ecc,[(199.1,81,1),(199.14,105,0),(206.62,109),(211.7,112),(227.72,111.2,2),(228.7,83)],[bushing(),inner,wall])
fine(228.11,111.4,graded('Bushing / bevel','71686a','403c3f',exposure(.77,.188)),ecc,1.35)
fine(211.7,112.25,graded('Bushing / polished','f9f4f1','b6b1ae',exposure(.313,.061)),ecc,1.28)
fine(215.74,41.2,wire_glass if night else rim,primary,1.461)
mould('Drive / seat',primary,[(214.1,41.3),(217,35.7),(227,28.8)],graded('Base / graphite','8d8483','443f40',exposure(.49,.487)))
strip('Crescent / amber film',204,220.8,110,131.2,109.1,222.3,gate,primary)
strip('Crescent / lower facet',204,219.4,108.37,110,109.1,222.3,rail,primary)
strip('Crescent / top edge',217.9,220,131.1,131.7,109.1,222.1,leader_edge,primary)
# Film pickup is swept with the rest of the loop in leader.py.
for rr,zz,mt,w in [(344.39,149.37,rim,1.46),(246.4,157.65,rim,1.43),(363.9,131.35,haze_mat,.79),(357.1,139.1,haze_mat,.91),(203.5,110.25,rim,.882),(218.6,129.56,haze_mat,.71),(221.6,131.18,haze_mat,.63),(213.5,44.1,wire_glass,.97),(355,3.1,haze_mat,.923),(349,12.66,haze_mat,1.25),(370,60.2,wire_glass,.88)]:
 if rr<342 or zz<104:fine(rr,zz,mt,primary,w)
 else:fine(rr,zz,mt,primary,w,'Drive / interrupted rim',-39,251.7)
# Interrupted grip and lugs. Repeated ribs are cut into the side wall.
paths=[];marks=[]
for j in range(214):
 a=j*tau/214
 if 16<j<66 or 81<j<138 or 153<j<176:continue
 u,v=cos(a),sin(a)
 paths.append([(u*357.64,-v*357.64,67),(u*358.8,-v*358.8,79),(u*361.72,-v*361.72,111),(u*361.71,-v*361.71,128)])
 marks.append([(u*360.7,-v*360.7,108),(u*361.76,-v*361.76,116)])
strokes('Serration / flutes',paths,rib,5.92,p=primary,detail=0)
strokes('Serration / glints',marks,frost_mat,1.63,p=primary,detail=0)
for a0,a1 in [(160,176),(183,230),(58,110),(-103,-58),(-11,35)]:
 strip('Drive / retaining shell',356,365.7,63,87,a0,a1,bevel,primary,50)
for a0,a1 in [(109,163),(184,229)]:
 strip('Drive / brake',353.7,378.83,65,81,a0,a1,lower,primary,61)
 strip('Drive / proud edge',375.3,378.3,81,88,a0,a1,rib,primary,61)
# Paired tooling lines, stepped spacers and tangencies at the film join.
for ang in [94.14,106.72,109.17,139.64,176.65,171.83,247.67,250.32,310.71,334.54]:
 u,v=cos(radians(ang)),sin(radians(ang))
 mark=bevel if ang in (94.14,106.72,247.67,310.71) else clear_band
 if night:mark=wire_glass
 pts=[(244*u,-244*v,157.95),(344*u,-344*v,149.65),(358*u,-358*v,139.5),(365*u,-365*v,127),(368*u,-368*v,70)]
 if 32<ang<=108.3:pts=[(x,y,z-36.51*smooth(ang,38,94)*smooth(hypot(x,y),246,335)*smooth(z,87,141)) for x,y,z in pts]
 stroke('Injection line',pts,mark,1.61,p=primary)
 stroke('Moulded lip',[(x+v*2.26,y+u*2.26,z+.21) for x,y,z in pts],haze_mat,1.82,p=primary)
for a0,a1,rr,n in [(89,115,277,12),(-77,-31,337,7),(68,102,317,7),(199,228,250,3),(125,179,298,6),(70,138,240,9)]:
 strip('Internal lap',rr,rr+n,137,139,a0,a1,haze_mat,primary,56)
def seat():
 if night:return graded("Base lip","","")
 m,t,out=shader('Base lip / internal','7c7272')
 path=node(t,'LightPath',-1390,109)
 depth=path.outputs['Transparent Depth']
 vis=mixlist(t,mathnode(t,'MULTIPLY',depth,.071,-1020,104),[(0,.84),(.22,.71),(.4,.132),(.66,.046),(.89,.012)],-661,134)
 wire(t,mix(t,variable(t,exposure(0,1),'Rotation',-441,410),col('998f8f'),col('383438')),out)
 lighting(m,t,mathnode(t,'MULTIPLY',vis,variable(t,exposure( .232,1),'Opacity',-748,-394),-128,-206))
 return m
mould('Drive / lower baffle',primary,[(248.5,1.1),(240,11.6),(233.95,21),(235,23.87),(248,10.77),(258.56,3)],seat())
fine(234,22.31,graded('Lower baffle / reflective','b6afad','dfdad5',exposure(.075,.558)),primary,1.31)
for start,end in [(54,99),(-87,0),(105,180),(201,229)]:
 strip('Drive / shoe',335,358,3.1,28.3,start,end,lower,primary,41)
for j in range(6):
 a=radians(75.1+4.13*j)
 peg=spin_mesh('Pawl / axle',[(.1,12),(5,12),(7,34),(4.2,65),(.1,67)],wall,primary,(348*cos(a),348*sin(a),0),18)
 peg.rotation_euler.y=radians(-12)
 if night:
  peg.data.materials[0]=graded('Drive / stop','','')
  peg.rotation_euler.y=radians(1.3)
  peg.scale=(1.04,1.02,.451)
  for v in peg.data.vertices:
   if v.co.xy.length>2.6:v.co.xy=v.co.xy.normalized()*6.39
  for f,v in track.items():
   az=radians((53.04,59.34,65.71,72.07,80.36,87.21)[j]+(v[3]-170.767)*.071)
   rr=(355.8,355.4,355.7,355.45,354.22,353.27)[j]
   key(peg,'location',f,(rr*cos(az),rr*sin(az),7.32))
section('05    Follower Ø 457.6')
# The hub is pressed slightly to the right of the transparent cover.
mould('Follower / sloping disc',spindle,[(226.8,66,1),(228.8,92.82,0),(208,95.3,0),(146.68,100.94,1),(136.2,90.2,1),(137.2,71,2)],[roof('Glass / follower',True),clear_band,bevel])
mould('Follower / nesting surface',spindle,[(132,68),(140,69,2),(159,73,0),(179,69),(204,64,1),(216,54)],[clear_band,shadow,core])
well=group('Follower / coaxial seat',625.55,-197.9,0,wheel)
def polished_seat():
 if night:return well_lining()
 m,t,out=shader('Core / reflected sleeve','847977')
 v=node(t,'TexCoord',-1810,38).outputs['Generated'];q=sep(t,v,2,-1540,170)
 density=mixlist(t,q,[(0,.89),(.05,.804),(.181,.85),(.336,.813),(.411,.66),(.586,.841),(.626,.667),(.78,.573),(.92,.465),(1,.38)],-1212,-344,'EASE')
 channel=mixlist(t,q,[(0,'654247'),(.061,'653a31'),(.2,'59231f'),(.299,'6d564e'),(.465,'888484'),(.53,'a39f9b'),(.582,'686162'),(.634,'706767'),(.72,'928e8b'),(.936,'786867'),(1,'574541')],-1081,570,'EASE')
 white=mixlist(t,q,[(0,'574f51'),(.032,'9c9392'),(.094,'ebe6e3'),(.31,'eee7e4'),(.593,'e8e3de'),(.79,'e4dfd8'),(.94,'b6acac'),(1,'776a6a')],-690,980,'EASE')
 wire(t,mix(t,variable(t,[(1025,.06),(1095,.06),(1104,.365),(1115,.946),(1120,1)],'Rotation',-479,580),white,channel),out)
 lighting(m,t,density)
 return m
mould('Follower / throat',well,[(73,-35.1),(79.8,-21),(91.7,-7),(97.4,8),(105,25),(111,46),(124,63)],polished_seat())
fine(74.7,-44.3,graded('Magnetic stop','c1b9b5','544f53',exposure(.516,.778)),well,1.6)
mould('Follower / backing',spindle,[(128,29,0),(153,25,1),(195,4,2),(217,17,2),(218,33,1),(215,54,0)],[lining,shadow,wall])
mould('Follower / grooved wall',spindle,[(196,8),(212,13,1),(215,17),(216,25,2),(208,37,0),(211,41),(212,57,2),(217,66)],[wall,lining,core])
sc=group('Follower / winding offset',10.22,-5.25,-3.52,spindle)
sc.scale.x=.962
amber_hub=mould('Follower / amber annulus',sc,[(98.2,67.3,0),(98.4,70,0),(99.4,74.4,0),(125.6,74.4,0),(130.6,72,0),(131.5,66,0),(130.2,64.8)],[hub,gate],True)
for v in amber_hub.data.vertices:
 if hypot(v.co.x,v.co.y)<108:v.co.x+=3.74;v.co.y+=.24
mould('Follower / side reflection',spindle,[(132.2,63),(137,76),(146.2,92,1),(154,92.1),(169,87,0),(202,59,1)],[core,clear_band])
mould('Follower / lower coil',spindle,[(188,19,0),(204.3,20),(214.8,22,0),(214.8,30),(197,29)],[stator,gate],True)
mould('Follower / upper coil',spindle,[(187,35,0),(216.3,38.5,0),(216.03,50,0),(204.1,52),(189,42)],[stator,gate],True)
mould('Follower / cast jacket',spindle,[(221.2,9),(224.1,17),(225,32),(223.9,62),(226,81),(228.41,93)],graded('Outer casing / gloss','c3b6b0','393639',exposure(.211,.317)))
mould('Follower / shoulder',spindle,[(142,92),(148,101),(152,99),(157,94)],graded('Shoulder / glossy','6b5655','595657',exposure(.615,.412)))
mould('Follower / catches',spindle,[(208,24),(204,42),(197,55),(163,61)],graded('Coils / reflection','897062','312b2e',exposure(.172,.495)))
for rr,zz,mt,w in [(146.68,101.08,rim,1.34),(228.55,93,rim,1.32),(217,17,clear_band,.84),(139.8,89.5,haze_mat,.62),(207.8,95.4,clear_band,.98),(192.8,66.6,haze_mat,.93),(215,32,haze_mat,1.08),(132.6,73,haze_mat,.72)]:
 fine(rr,zz,mt,spindle,w)
for ang in [45.74,47.12,116.26,233.12,269.01,303.42]:
 u,v=cos(radians(ang)),sin(radians(ang))
 stroke('Latch / seam',[(149*u,-149*v,101.1),(229*u,-229*v,93.2),(226*u,-226*v,66),(214*u,-214*v,18)],clear_band,1.5,p=spindle)
for a0,a1 in [(31,193),(225,353)]:
 strip('Follower / latch',216.5,220.1,18,56,a0,a1,clear_band,spindle,74)
