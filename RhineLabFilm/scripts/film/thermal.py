"""Three rotating thermal shells, a diffracted nucleus and a two-axis reader."""
section('04.1    Thermal field')
core=group('Thermal field',1377,511,0,bench)
for f,x,rad in [(3085,1377,.984),(3190,1380,.998),(3260,1385,1.009),(3372,1393,1.035)]:
 shift(core,f,x-3,510);size(core,f,rad*1.009,rad,.976)
def synapse(name,inside):
 # Isodensity contours of several octaves fall across the moving surface.
 m,t,out=shader(name,'fbf4ef')
 xyz=node(t,'TexCoord',-2180,60).outputs['Generated']
 geo=node(t,'NewGeometry',-2125,718)
 normal=geo.outputs['Normal']
 nz=sep(t,normal,2,-1942,664);nx=sep(t,normal,0,-1910,959)
 facing=mathnode(t,'ABSOLUTE',nz,0,-1748,674)
 def flux(scale,yy,swirl):
  n=node(t,'TexNoise',-1840,yy);n.noise_dimensions='3D';wire(t,xyz,n.inputs[0])
  for key0,v in [('Scale',scale),('Detail',4.68),('Roughness',.574),('Distortion',swirl)]:n.inputs[key0].default_value=v
  return n.outputs['Fac']
 n=flux(2.53 if inside else 1.413,174,.428 if inside else .209)
 holes=flux(12,-301,.439)
 strata=flux(3.48,-725,.189)
 diff=mathnode(t,'ABSOLUTE',mathnode(t,'SUBTRACT',n,.50,-1495,137),0,-1288,167)
 lines=mixlist(t,diff,[(0,1),(.0042,.856),(.0084,.316),(.014,.113),(.041,0)],-1094,88)
 intensity=mixlist(t,holes,[(.25,.112),(.421,.335),(.553,.58),(.754,1)],-1237,-248)
 rim=mixlist(t,facing,[(0,.99),(.084,.864),(.137,.474),(.227,.284),(.477,.086),(.857,.007),(1,0)],-1276,752)
 dusk=mixlist(t,nx,[(0,.943),(.51,.48),(1,.116)],-1130,1166)
 mark=mathnode(t,'MULTIPLY',lines,intensity,-722,72)
 corona=mathnode(t,'MULTIPLY',rim,dusk,-703,804)
 # Two close isolines split the filaments. A second, finer octave
 # intersects them and a broken contour traces the outer shell.
 delta=mathnode(t,'ABSOLUTE',mathnode(t,'SUBTRACT',strata,.455,-1519,-467),0,-1322,-521)
 hair=mixlist(t,delta,[(0,.967),(.0027,.872),(.007,.248),(.014,0)],-968,-705)
 by=mathnode(t,'MULTIPLY',hair,intensity,-681,-525)
 strata2=mathnode(t,'MULTIPLY',by,.955 if inside else .823,-421,-648)
 split=mixlist(t,diff,[(0,0),(.021,0),(.025,.41),(.029,.088),(.032,0)],-951,398)
 sideband=mathnode(t,'MULTIPLY',split,intensity,-592,446)
 extra=mathnode(t,'ADD',mark,sideband,-395,104,True)
 base=mathnode(t,'MULTIPLY',extra,1.31 if inside else 1.265,-226,174,True)
 power=mathnode(t,'MAXIMUM',base,strata2,-66,111)
 occ=sep(t,node(t,'TexCoord',-1662,1629).outputs['Window'],0,-1365,1616)
 side=mixlist(t,occ,[(.6,.99),(.731,.738),(.789,.301),(.824,.147)],-1101,1510)
 corona=mathnode(t,'MULTIPLY',corona, .066 if inside else side,-474,712)
 # A narrow directional highlight on the top-left cap attenuates
 # the transmitted filaments at the opposite limb of the globe.
 if not inside:
  wx=sep(t,node(t,'TexCoord',-2048,2106).outputs['Window'],1,-1755,2116)
  top=mixlist(t,wx,[(.297,.218),(.416,.012),(.533,.021),(.606,.379),(.655,.998)],-1250,2157)
  south=mixlist(t,wx,[(.30,1),(.401,.918),(.495,.062),(.543,0)],-1244,2539)
  fall=variable(t,[(3087,.276),(3111,.311),(3139,.493),(3183,.82),(3225,1.04),(3250,.741),(3305,.219),(3358,.468)],'Thermal rise',-1262,2797)
  band=mathnode(t,'MULTIPLY',south,fall,-920,2415)
  lamp=mathnode(t,'ADD',top,mathnode(t,'MULTIPLY',side,.545,-782,1712),-476,1734,True)
  lamp=mathnode(t,'ADD',lamp,band,-247,2343)
  light=mathnode(t,'MULTIPLY_ADD',lamp,.772,-246,1700)
  light.node.inputs[2].default_value=.289
  power=mathnode(t,'MULTIPLY',power,light,15,1319)
  corona=mathnode(t,'MULTIPLY',corona,lamp,-203,1142)
  corona=mathnode(t,'MULTIPLY_ADD',corona,1.27,104,1037)
  haze0=mathnode(t,'MULTIPLY',lamp,rim,-119,840)
  wire(t,mathnode(t,'MULTIPLY',haze0,.236,51,722),corona.node.inputs[2])
 a=mathnode(t,'ADD',power,corona,300,534,True)
 tint='ab6619' if inside else '242028'
 clr=mix(t,a,col('fdfaf5' if inside else 'f1f0f2'),col(tint),56,296)
 wire(t,clr,out)
 u=mathnode(t,'ADD',a,.036 if inside else .061,-34,-221,True)
 v=node(t,'TexCoord',-1286,-744).outputs['Window']
 ty=sep(t,v,1,-978,-755)
 head=variable(t,[(3085,.748),(3087,.695),(3090,.568),(3093,.461),(3096,.315),(3099,.13),(3103,.023)],'Scanner',-706,-945)
 expose=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',ty,head,-407,-632),30,-189,-565,True)
 lighting(m,t,mathnode(t,'MULTIPLY',u,expose,242,-284))
 return m
# Opal backing and a diffuse glint at the centre of the assembly.
frost=scan(cap_shader('Diffuse light','latex',.496,'f8f5f0'),3085,3103,width=.035)
# The emulsion disappears at the rear-right quadrant. It must not leave
# a bright, solid circular rim behind the rotating filament shell.
t=frost.node_tree
v=node(t,'TexCoord',-1786,1006).outputs['Generated']
u0=node(t,'VectorMath',-1454,1062);u0.operation='MULTIPLY_ADD'
u0.inputs[1].default_value=(1,1,0);u0.inputs[2].default_value=(-.46,-.533,0)
wire(t,v,u0.inputs[0])
distance=node(t,'VectorMath',-1138,988);distance.operation='LENGTH';wire(t,u0.outputs[0],distance.inputs[0])
density=mixlist(t,distance.outputs['Value'],[(.11,.795),(.317,.676),(.411,.36),(.477,.041),(.502,0)],-826,733)
u=t.nodes['Emission'].inputs[1].links[0].from_socket
sheet=mathnode(t,'MULTIPLY',u,density,299,-536)
for edge in list(u.links):
 if edge.to_node!=sheet.node:wire(t,sheet,edge.to_socket)
globe=sphere('Photographic backing',(14,-2,-256),228,frost,core,114,64);globe.scale.z=.083
outer=sphere('Conductive filament',(1,-3,0),218,synapse('Corona',False),core,118,84)
inner=sphere('Inner layer',(-7,0,0),179,synapse('Thermal gradient',True),core,88,56)
for f in range(3084,3397,26):
 rot(outer,f,32+.294*(f-3084),-.57*(f-3084),12+.197*(f-3084))
 rot(inner,f,192,-66+.416*(f-3084),-7+.041*(f-3084))
kernel=group('Energy / core',-22,5,229,core)
radial('Convection',kernel,0,0,118,114,'b76d0a','e7ac2d',.812,.719,2)
radial('Light scattering',kernel,0,0,161,161,'cd8614','fef5e2',.378,.246,1)
disc('Seed',0,0,5,'b5631d',4,kernel)
rays=group('Light spokes',z=5,p=kernel)
for i in range(16):
 a=i*tau/16+.181*sin(i*2.96)
 g=group('Spoke',p=rays)
 pts=[(3,-3.01),(randomizer.randint(23,47),.22),(3,2.23)]
 poly('Spoke',pts,glass('9c540e',.924 if i%2 else .587),0,g)
 g.rotation_euler.z=a
for f in [3085,3150,3230,3300,3368]:rot(rays,f,5,.055*(f-3100),.466*(f-3084))
corona=group('Fanning rays',p=kernel,z=4.51)
blades=[]
for j in range(20):
 a0=.77+j*.048
 u=3.6+sin(4.6*j)**2*12.
 v=25+7*cos(4.13*j)+11*abs(sin(2.7*j))
 blades.append([(u*cos(a0),u*sin(a0)),(v*cos(a0),v*sin(a0))])
strokes('Jet',blades,glass('bc7716',.532),1.02,.62,corona)
for f,dy in [(3093,0),(3175,144),(3290,327),(3364,444)]:rot(corona,f,0,0,dy)
visibility(kernel,(3092,3372))
scale_plate=group('Calibration • rotating scale',-10,0,185,core)
for ring,r0,r1,count0,width,c in [(0,89,181,104,1.046,glass('784115',.131)),(1,5,45,110,.898,glass('c9821d',.501))]:
 lines=[]
 for j in range(count0):
  a=tau*j/count0
  if not ring and cos(3*a+.39)<.086:continue
  t0=r0+4*sin(a*2.56) if ring else r0+14*sin(a*3+.6)
  t1=r1+5*cos(a*7.73)+3*sin(a*3.1) if ring else r1+16*sin(a*4+.5)
  lines.append([(t0*cos(a),t0*sin(a)),(t1*cos(a),t1*sin(a))])
 strokes('Graduation',lines,c,width,0,scale_plate)
 if not ring:strokes('Graduation ends',[[(.97*x,.97*y),(x,y)] for _,(x,y) in lines],glass('a45c1e',.762),1.5,1,scale_plate)
for f in range(3095,3378,42):rot(scale_plate,f,17*sin(f*.045),17*sin(f*.021),-.79*(f-3095))
visibility(scale_plate,(3093,3370))
# A linked reflection below the specimen, narrowed by the plane angle.
mirror=group('Light table / reflection',1417,980,-350,bench);mirror.scale=(1.031,-1.031,1.031)
copy_layer=duplicate(outer,'Mirror of the filament',mirror,(0,0,0))
# Binding a copied Action without an action slot can silently leave
# the duplicate static. Drive the reflected transform in local space.
link=copy_layer.constraints.new('COPY_ROTATION')
link.target=outer;link.owner_space='LOCAL';link.target_space='LOCAL'
reflected=outer.active_material.copy();reflected.name='Defocused energy reading';t=reflected.node_tree
qv=sep(t,node(t,'TexCoord',-1454,-1072).outputs['Window'],1,-1105,-1295)
hv=mixlist(t,qv,[(.164,0),(.262,.892),(.311,.994)],-303,-1154)
qx=sep(t,node(t,'TexCoord',-1495,-1550).outputs['Window'],0,-1257,-1756)
fade=mixlist(t,qx,[(.59,1),(.674,.928),(.758,.604),(.842,.006)],-812,-1507)
hv=mathnode(t,'MULTIPLY',hv,fade,8,-1416)
ln=t.nodes['Emission'].inputs[1].links[0];u=ln.from_socket
g0=mathnode(t,'MULTIPLY',u,hv,263,-589)
for edge in list(u.links):
 if edge.to_node!=g0.node:wire(t,g0,edge.to_socket)
copy_layer.material_slots[0].link='OBJECT';copy_layer.material_slots[0].material=reflected
life(copy_layer,3097,3368)
# Thin, off-centre bands along the shell. They also appear, foreshortened,
# in the glass underneath it. Position in space matters: the brightest
# filaments wrap around the contour toward the key light.
def stream(name,temperature,radius,dx,dy,speed):
 m,t,out=shader(name,'9a651b' if temperature else '29222d')
 co=node(t,'TexCoord',-2046,-72)
 v=co.outputs['Generated']
 nx=node(t,'TexNoise',-1722,574);nx.noise_dimensions='3D'
 wire(t,v,nx.inputs[0])
 nx.inputs['Scale'].default_value=3.77 if temperature else 2.57
 nx.inputs['Detail'].default_value=6.5;nx.inputs['Roughness'].default_value=.58
 nx.inputs['Distortion'].default_value=.347
 noise=nx.outputs['Fac']
 shear=mixlist(t,noise,[(.363,0),(.418,.028),(.425,.521),(.467,.087),(.501,.187),(.526,.921),(.536,.34),(.609,.019),(.647,.37),(.717,0)],-1241,580)
 facing=sep(t,node(t,'NewGeometry',-1714,-97).outputs['Normal'],2,-1343,-89)
 view=mixlist(t,mathnode(t,'ABSOLUTE',facing,0,-1052,-54),[(0,.218),(.126,.643),(.364,1),(.492,.734),(.783,.405),(.851,.099),(.903,.092),(1,.201)],-809,-35)
 side=sep(t,co.outputs['Window'],0,-1351,-552)
 if temperature:lamp=mixlist(t,side,[(.617,.139),(.735,.605),(.773,.728),(.831,.161)],-807,-446)
 else:lamp=mixlist(t,side,[(.589,.824),(.705,.69),(.774,.454),(.826,.058)],-793,-472)
 alpha=mathnode(t,'MULTIPLY',shear,view,-442,393)
 u=mathnode(t,'MULTIPLY',alpha,lamp,-219,228)
 u=mathnode(t,'MULTIPLY',u,.467 if temperature else .433,-21,372)
 ty=sep(t,co.outputs['Window'],1,-1233,-983)
 pos=variable(t,[(3085,.748),(3087,.695),(3090,.568),(3093,.461),(3096,.315),(3099,.13),(3103,.023)],'Scanner',-892,-1258)
 show0=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',ty,pos,-473,-758),30,-179,-572,True)
 lighting(m,t,mathnode(t,'MULTIPLY',u,show0,154,153))
 q=sphere(name,(dx,dy,0),radius,m,core,97,65)
 for f in range(3084,3389,43):rot(q,f,-62+.37*(f-3084),86+speed*(f-3084),4+.11*(f-3084))
 qq=duplicate(q,'Reflected '+name,mirror,(dx,dy,0));qq.animation_data_clear()
 k=qq.constraints.new('COPY_ROTATION');k.target=q;k.owner_space='LOCAL';k.target_space='LOCAL'
 m1=m.copy();m1.name='Glass / '+name
 tree=m1.node_tree
 ty1=sep(tree,node(tree,'TexCoord',-1250,-1562).outputs['Window'],1,-944,-1524)
 dim=mixlist(tree,ty1,[(.148,0),(.21,.343),(.312,.673)],-521,-1392)
 power0=tree.nodes['Emission'].inputs[1].links[0].from_socket
 duck=mathnode(tree,'MULTIPLY',power0,dim,375,-447)
 for edge in list(power0.links):
  if edge.to_node!=duck.node:wire(tree,duck,edge.to_socket)
 qq.material_slots[0].link='OBJECT';qq.material_slots[0].material=m1
 life(qq,3097,3368)
stream('Steam',False,211,-3,6,.473)
stream('Plasma',True,174,3,4,-.253)
for x,y in [(51,-143),(-24,112)]:
 life(disc('Point',x,y,4.43,'0e0803',234,core),3107)
# Flourescent reader ticks are independent of the particle sphere.
section('04.2    Thermal resources / reader')
finder=group('Crosshair',1328,518,14,front)
orbit('Inner bearing',0,0,28.6,'30291c',1.31,6,finder)
for i in range(4):
 g=group('Quadrant',p=finder)
 g.rotation_euler.z=pi*.5*i
 orbit('Target',0,0,78,'ffffff',2.86,0,g,start=3.34,end=86.66,n=38)
 stroke('Target',[(77.7,4.18),(529 if i%2==0 else 510,4.18)],'ffffff',2.61,0,g)
for f,x,k,turn in [(3084,1321,.2,-16),(3092,1321,.83,-4),(3102,1320,.98,.47),(3160,1323,.988,.82),(3250,1332,1,.81),(3369,1341,1.03,.71)]:
 shift(finder,f,x,517);rot(finder,f,0,0,turn);size(finder,f,k)
visibility(finder,(3085,3369))
stripefill('Screen',1090,317,139,139,back,1,glass('babdc0',.362),21,.21)
growth(tile('Orange reading',1753,701,95,89,glass('ef9827',.533),2,back),3090,10)
ch1=mounted('Reading',1484,471,6,front,-.52)
text('THERMAL RESOURCES',0,0,203,13,'121412',1,ch1,'DemiBold',at=(3149,3159))
ch2=group('Thermal chart',1497,561,8,front)
for i in range(3):
 border('Load',0,i*23,202,14,glass('181817',.861),1.88,2,ch2)
 meter=plate('Thermal chart',0,i*23,202,14,glass('302c23',.513),3,ch2)
 for fr,u in [(3131,.04),(3137,.23+i*.141),(3139,.315+i*.163),(3144,.308+i*.164),(3184,.313+i*.16),(3248,.316+i*.189),(3348,.401+i*.157)]:size(meter,fr,u,1,1)
growth(ch2,3131,8,'x')
abstract(front,954,406,83,3160)
lead=stroke('Studied area',[(1058,432),(1214,541),(1220,541)],glass('1e1e1a',.775),2.28,3,bench)
endpoint(lead,9,3114)
life(lead,3114)
life(disc('Studied area',1220,541,5,drk,4,bench),3121)
panel=mounted('Source of energy',894,522,21,front,-1.27)
opalb(0,0,353,107,glass('fffefe',[(3085,0),(3093,.22),(3109,.681),(3134,.69),(3160,.66),(3358,.658)]),0,panel)
opalb(36,16,332,107,glass('b3aa99',[(3084,0),(3097,.05),(3112,.198)]),-1,panel)
stroke('Topline',[(-43,-5),(352,-5)],'ffffff',2.2,2,panel)
growth(panel,3084,4,'x')
text('STUDY / EXPLOIT',53,22,130,12.82,'4c504e',2,panel,'Medium',at=(3093,3096))
# Words on the strip roll past a fixed mask; letter height never collapses.
m,t,out=shader('Reader / shutter','0d1413')
ob=node(t,'TexCoord',-1214,110);ob.object=panel
local=sep(t,ob.outputs['Object'],1,-968,122)
clip0=mathnode(t,'LESS_THAN',local,-32,-671,218)
clip1=mathnode(t,'GREATER_THAN',local,-108,-671,43)
lighting(m,t,mathnode(t,'MULTIPLY',clip0,clip1,-452,129))
for a,z,txt,w in [(3089,3121,'ORIGINIUM',264),(3125,3142,'SUNLIGHT',253),(3144,3171,'GEOTHERM',282),
                  (3176,3201,'BIOTHERM',257),(3204,3370,'ENERGY',192)]:
 entry0=group('Read / '+txt,53,44,4,panel)
 text(txt,0,0,w,36.21,m,1,entry0,'DemiBold')
 roll=[(a-1,-8),(a,4),(a+1,13),(a+2,23),(a+3,32),(a+4,39),(a+6,43.4),(a+10,44),(z-6,44)]
 if z<3370:roll.extend([(z-4,46),(z-3,56),(z-2,78),(z-1,99),(z,110),(z+1,141)])
 for f,y in roll:shift(entry0,f,53,y)
 visibility(entry0,(a,z))
