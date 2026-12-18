"""A broken splash built from continuous swept sheets, capillary tips and droplets."""
section('04.1    Water / crest and sheets')
water=group('Meniscus',1344,495,0,bench)
for f,x,a in [(4221,1336,8.46),(4245,1339,3.61),(4258,1341,0),(4301,1347,-9.81),(4365,1352,-26.46)]:
 shift(water,f,x,495);rot(water,f,-2.8,a,0)
# The bench light is reflected by a stretched interface. Disturb the
# reflection at the small scale only, keeping larger faces coherent.
def watercap(name,gain,color,turbulence):
 m=cap_shader(name,'water',gain,color)
 t=m.node_tree
 tex=next(v for v in t.nodes if v.type=='TEX_IMAGE')
 original=tex.inputs[0].links[0].from_socket
 q=node(t,'TexCoord',-1854,1068).outputs['Generated']
 ripples=node(t,'TexNoise',-1552,1126)
 ripples.inputs['Scale'].default_value=8.8;ripples.inputs['Detail'].default_value=4.76
 ripples.inputs['Distortion'].default_value=.354;ripples.inputs['Roughness'].default_value=.629
 wire(t,q,ripples.inputs[0])
 delta=node(t,'VectorMath',-1267,978);delta.operation='MULTIPLY_ADD'
 delta.inputs[1].default_value=(turbulence,turbulence,turbulence)
 delta.inputs[2].default_value=(-turbulence*.5,)*3
 wire(t,ripples.outputs[1],delta.inputs[0])
 mod=node(t,'VectorMath',-972,836);mod.operation='ADD'
 wire(t,original,mod.inputs[0]);wire(t,delta.outputs[0],mod.inputs[1])
 wire(t,mod.outputs[0],tex.inputs[0])
 gate=variable(t,[(4218,.873),(4222,.789),(4226,.715),(4231,.62),(4234,.519),(4237,.388),(4240,.182),(4244,.04)],'Sweep',-1078,-778)
 ty=sep(t,node(t,'TexCoord',-1509,-426).outputs['Window'],1,-1177,-429)
 u=mathnode(t,'SUBTRACT',ty,gate,-821,-536)
 mask=mathnode(t,'MULTIPLY',u,92,-627,-686,True)
 out=t.nodes['Emission'].inputs[0]
 glow=mixlist(t,u,[(0,.986),(.021,.57),(.073,.073),(.141,.007),(.235,0)],-527,-456)
 wire(t,mix(t,glow,out.links[0].from_socket,(1.16,1.13,1.102,1),158,82),out)
 lighting(m,t,mask)
 return m
liquid=watercap('Water / specular',.881,'928176',.225)
milk=watercap('Water / defocused',.524,'f3f0e8',.256)
highlight=watercap('Water / edge',.93,'e9dbcb',.303)
foam=watercap('Water / turbulent turn',.812,'605343',.478)
silk=watercap('Water / return',.721,'b5a394',.071)
def strand(name,points,z=0,aspect=.82,m=liquid,detail=18,n=27,swirl=1):
 controls=[Vector(pt) for pt in points];nr=len(controls)-1
 def path(u):
  u=max(0,min(nr,u));k=min(int(u),nr-1);t=u-k
  a,c,d,e=(controls[max(0,min(nr,k+i))] for i in [-1,0,1,2])
  return (c*2+(d-a)*t+(a*2-c*5+d*4-e)*t**2+(c*3+e-d*3-a)*t**3)*.5
 vs=[];fs=[];disps=[]
 for i in range(nr*detail+1):
  u=i/detail;x,y,rad=path(u);q=path(u+.015)-path(u-.015)
  dx,dy=q[1],-q[0];k=max(.0001,hypot(dx,dy));dx/=k;dy/=k
  rad=max(.32,rad)
  for j in range(n):
   a=j*tau/n
   wave=.060*sin(11.3*u+5*a+1.44*sin(u*4.3))*exp(-.46*(u-4.28)**2)+sin(3.0*a+u*1.93)*.121+sin(5*a-u*2.11)*.047+sin(1.6*u+3.14+a*2)*.195+sin(u*7.55+a*3)*.021
   rr=rad*(1+swirl*wave)
   xx=x-534+dx*rr*cos(a)
   yy=350-y-dy*rr*cos(a)
   zz=z+rr*aspect*sin(a)+swirl*(5.2*sin(u*1.27)+2.1*cos(u*3.42))
   vs.append((xx,yy,zz));disps.append((dx*rr*.052,-dy*rr*.052,rr*.074))
   if i>0:fs.append((i*n+j,i*n+(j+1)%n,(i-1)*n+(j+1)%n,(i-1)*n+j))
 o=mesh(name,vs,fs,m,water)
 for face in o.data.polygons:face.use_smooth=True
 if len(vs)>1600:
  base=o.shape_key_add(name='Resting surface')
  key1=o.shape_key_add(name='Flow',from_mix=False)
  for i,v in enumerate(disps):
   dx,dy,dz=v;damp=sin(1.68*(i//n)/detail+i%n*tau/n*4)
   key1.data[i].co+=Vector((dx*damp,dy*damp,dz*damp))
  for f,k in [(4220,0),(4284,.938),(4363,.25)]:key(key1,'value',f,k)
 return o
lower=strand('Crescent / lower lip',[(296,301,1),(316,363,9),(342,421,16),(403,498,32),(478,526,40),(551,537,39),(626,518,36),(699,458,30),(751,385,17),(764,342,1)],15,.79,detail=27,n=48,swirl=.764)
crest=strand('Lower crest',[(348,422,1),(391,481,12),(432,501,19),(475,473,26),(510,472,25),(538,510,12),(589,519,16),(666,456,18),(722,388,9),(756,355,1)],35,.37,silk,detail=21,n=33,swirl=.44)
ribbon=strand('Caught ribbon',[(377,486,1),(430,511,4),(470,523,12),(509,525,7),(560,530,13),(570,506,4),(602,472,1)],60,.61,foam,detail=22,n=26)
strand('Separation',[(561,505,4),(602,489,27),(621,465,13),(625,442,2.1),(617,421,4),(611,396,14),(608,369,18),(575,346,19),(558,369,8),(561,379,1)],-97,.74,silk)
strand('Pinch',[(614,425,.37),(612,410,11),(613,393,16),(621,382,8),(625,354,3.1)],-84,.91,foam)
strand('Cove',[(604,493,7),(642,494,25),(673,481,20),(698,428,24),(716,393,15),(748,389,1)],-37,.63,silk)
strand('Inside spray',[(580,327,1),(595,329,6),(614,345,15),(644,356,8),(651,362,1)],-79,.68)
strand('Pale lip',[(300,317,2),(319,348,10),(350,383,16),(369,412,4),(391,453,10),(439,463,1)],-9,.77,milk)
strand('Above the gap',[(545,137,1),(575,145,19),(613,166,34),(654,192,38),(680,236,28),(699,267,13),(717,305,1)],58,.48,silk,detail=29,n=43,swirl=.81)
strand('Flow / crest',[(563,117,1),(595,132,12),(643,138,11),(679,175,11),(698,211,6),(713,261,1)],48,.83,highlight)
strand('Thin sheet',[(553,119,2),(586,132,13),(620,136,18),(662,180,21),(681,211,1)],72,.61,silk)
strand('Exit / drip',[(652,192,2),(646,222,4),(666,231,5),(681,262,22),(691,304,3),(695,331,1)],46,.58)
strand('Separation / top',[(417,115,1),(449,117,7),(484,125,9),(503,134,11),(528,119,6),(545,116,9),(553,107,1)],77,.91,foam)
strand('Crown',[(440,154,.5),(465,126,4),(484,121,4),(493,134,9),(523,156,4),(526,171,.7)],71,.91,highlight)
strand('Filament',[(431,159,.2),(443,143,4.7),(470,130,5),(496,129,4.1),(536,124,.3)],74,.74,foam)
strand('Dispersed spray',[(249,232,.3),(253,313,3),(295,345,4),(337,346,6),(363,320,2)],3,.88,milk)
for j in range(8):
 x0=415+j*18.23;y0=508+13*sin(j*.866)
 strand('Lip / secondary ripple',[(x0-18,y0-8,.2),(x0-7,y0,4.6),(x0+2,y0-4,8.2),(x0+7,y0+9,5.1),(x0+20,y0+2,.1)],73+j%3*6,.72,foam,detail=17,n=23)
for i in range(48):
 if i<28:x,y=randomizer.uniform(374,623),randomizer.uniform(74,180);m=highlight
 elif i<41:x,y=randomizer.uniform(245,369),randomizer.uniform(235,433);m=milk
 else:x,y=randomizer.uniform(585,650),randomizer.uniform(328,431);m=liquid
 rad=randomizer.uniform(1.9,7.54)
 o=sphere('Droplet',(x-534,350-y,randomizer.uniform(-27,43)+(76 if i<28 else 0)),rad,m,water,18,14)
 o.scale=(randomizer.uniform(.61,1.39),randomizer.uniform(.7,1.53),1);o.rotation_euler.z=randomizer.uniform(-pi,pi)
 for f,y0 in [(4222,-3),(4293,0),(4363,5)]:shift(o,f,x-534+(f-4293)*.03,y-350+y0)
for x,y,rad in [(532,165,14),(432,79,8),(652,310,8),(672,289,6),(657,319,8),(720,341,5),(567,365,11)]:
 sphere('Droplet',(x-534,350-y,66 if y<201 else -76),rad,highlight,water,26,18)
strand('Curled tail',[(656,335,1),(659,324,7),(666,309,6),(667,302,1)],62,.49,silk)
strand('Flared edge',[(558,137,.5),(582,113,9),(601,126,9),(645,149,11),(665,184,2)],87,.67,highlight)
strand('Bubbling edge',[(711,429,.22),(735,389,9),(744,368,8),(751,352,4),(764,340,.5)],14,.54,highlight)
strand('Outer filament',[(289,256,.3),(269,269,4.6),(258,304,1.3),(266,322,1.1),(315,359,2),(339,395,.31)],17,.68,milk)
strand('Swept bubble',[(285,334,.2),(313,343,7),(339,332,3.4),(356,323,5.9),(359,320,.1)],-21,.69,highlight)
# On the silvered shelf the lower half of the meniscus is visible. It
# follows the same rig including shape keys and the rotating curved lip.
reflection=group('Reflection on shelf',1368,929,-104,bench)
reflection.scale=(1.026,-.796,.878)
turn=group('Wet reflection',0,0,0,reflection)
rotator=turn.constraints.new('COPY_ROTATION')
rotator.target=water;rotator.owner_space='LOCAL';rotator.target_space='LOCAL'
ground=cap_shader('Low reflection','water',.613,'98836d')
t=ground.node_tree;v=node(t,'TexCoord',-973,-387).outputs['Window']
lighting(ground,t,mixlist(t,sep(t,v,1,-741,-488),[(.177,0),(.206,.117),(.241,.583),(.312,.737)],-380,-350))
for child in (lower,crest,ribbon):
 o=duplicate(child,'Water on glass',turn,(0,0,0))
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=ground
 life(o,4238)
section('04.2    Evolution / observations')
p=mounted('Evolution',1491,400,7,front,1.534)
opalb(0,0,233,60,'030d09',0,p,12)
text('EVOLUTION',12,18,207,24,'ffffff',2,p,'Bold')
border('Track',20,68,199,12,'171812',1.7,1,p)
q=plate('State',20,68,198,12,'171812',1,p)
for f,k in [(4236,.04),(4274,.079),(4359,.25)]:size(q,f,k,1,1)
growth(p,4235,6)
for f,x in [(4236,1550),(4241,1479),(4274,1484),(4350,1501)]:shift(p,f,x,400)
guide=group('Study / vector',1180,650,0,front)
for f,x,y,k in [(4235,1178,648,1),(4260,1180,650,1.004),(4301,1183,652,1.015),(4351,1188,655,1.024)]:
 shift(guide,f,x,y)
 size(guide,f,k,k,1)
selector=stroke('Selection',[(0,0),(148,-114),(285,-224)],'171717',2.8,1,guide)
endpoint(selector,9,4236);life(selector,4236)
halo(guide,285,-224,4276,42);halo(guide,0,0,4283,42)
for x,y in [(285,-224),(0,0)]:life(disc('Marked spot',x,y,5.21,'3b382f',4,guide),4245)
label=mounted('Environment',878,627,8,front,-1.72)
opalb(20,9,293,20,glass('b9b59e',.255),1,label)
text('ENVIRONMENT',0,0,292,24.8,drk,2,label,'Bold',at=(4248,4255))
growth(label,4245,8,'x')
abstract(back,882,659,73,4250)
stage=group('Response',893,406,1,back)
orbit('Probe',46,0,4.16,'23211d',1.54,2,stage)
for j in range(5):
 if j!=2:disc('Probe',j*23,0,3.39,'23211d',1,stage)
 disc('Shadow',4+j*23,18,3.39,glass('a39b88',.212),1,stage)
stroke('Signal',[(21,0),(44,0)],'22211e',1.74,1,stage)
growth(stage,4227,14,'x')
ill=group('Radiation',1034,519,4,back)
disc('Helios',0,0,55,'ef9623',1,ill)
disc('Glare',0,0,16,'fff4df',2,ill)
for dx,dy in [(9,114),(114,9)]:tile('Aperture',0,0,dx,dy,glass('fff5e4',.687),3,ill)
growth(ill,4233,14)
link0=stroke('Helios',[(1088,468),(1164,401),(1168,401)],glass('424642',.783),7.2,1,back)
endpoint(link0,7,4250);life(link0,4250)
text('001',1174,383,52,19,glass('353838',.93),3,back,'Label',at=(4258,4261))
life(tile('Small marker',1747,827,13,12,drk,2,back),4241)
waves=mounted('Water levels',1498,715,6,front,-2.167)
opalb(0,43,206,29,glass('9a784f',.427),0,waves)
for j in range(3):
 pts=[(i*2,j*20+5.7*sin(.175*i+1.39)) for i in range(104)]
 line=stroke('Water level',pts,drk,2.576,3,waves)
 # Travel inside the chart while the endpoints stay put.
 for i,k in enumerate(line.data.splines[0].points):
  for f,q0 in [(4240,0),(4255,0)]+[(v,smooth(v,4255,4273)) for v in range(4256,4367,5)]:
   key(k,'co',f,(i*2,-j*20-5.7*sin(.175*i+.10*(f-4263))*q0,0,1))
growth(waves,4235,5,'x')
for f,x,y in [(4233,1484,707),(4260,1498,711),(4301,1504,714),(4349,1512,718)]:shift(waves,f,x,y)
