"""Falling carmine. Solid vortices, free strands and separate wetting and
backlight responses. Units on the carrier correspond to a 770 mm field."""
s['view_frame']=7174
haze('000000')
for f,title in [(7120,'First contact'),(7123,'Descent'),(7128,'Return flow'),(7144,'Dilution'),(7197,'Break'),(7281,'Reprise'),(7299,'Solarize'),(7307,'Negative'),(7328,'Seal')]:tag(f,title)
section('01    Photometer • gate')
gate=group('Gate / 770',960,547)
for f0,diam in [(7120,748),(7141,758),(7180,779),(7201,790),(7280,828),(7306,841),(7312,841),(7373,872)]:
 size(gate,f0,diam/770,diam/770,1)
field=group('Chamber',-385,-385,p=gate)
letterbox(162,148,z=1580)
for x in (-875,875):tile('Side matte',x,0,980,1390,'000000',1500,gate)
def flip(t,positive,negative,x=280,y=120):
 exposure=variable(t,[(7298,0),(7299,.937),(7300,.937),(7301,0),(7306,0),(7307,1)],'Solarize',x-215,y-305)
 if isinstance(positive,float):positive=(positive,)*3+(1,)
 if isinstance(negative,float):negative=(negative,)*3+(1,)
 return mix(t,exposure,positive,negative,x,y)
def window():
 m,t,out=shader('Glass / backlight')
 v=node(t,'TexCoord',-1700,290).outputs['Generated']
 u=sep(t,v,0,-1440,190)
 c=mixlist(t,u,[(0,'665d5c'),(.011,'595657'),(.019,'181517'),(.088,'88878a'),(.25,'e2dddd'),(.383,'f0edef'),(.49,'e898ae'),(.533,'d987a0'),(.59,'e0b6bd'),(.67,'e6d8da'),(.785,'e7e3e4'),(.85,'b3b0b2'),(.944,'a8a6a7'),(.986,'696465'),(1,'313131')],-961,233)
 d=mixlist(t,u,[(0,'393839'),(.014,'0c0b0c'),(.08,'171717'),(.23,'050505'),(.41,'111111'),(.66,'070707'),(.788,'151515'),(.914,'0a0a0a'),(.992,'333333'),(1,'0c0c0c')],-941,-22)
 pivot=node(t,'TexNoise',-1030,600);wire(t,v,pivot.inputs[0]);pivot.inputs['Scale'].default_value=5.3
 n=mixlist(t,pivot.outputs['Fac'],[(0,.55),(.32,.73),(.66,.94),(1,1)],-670,640)
 light=mix(t,n,col('342e2e'),c,-414,360)
 wire(t,flip(t,light,d),out);return m
plate('Backlight',0,-143,770,1060,window(),-800,field)
for x in [2,766]:
 plate('Gate flare',x,-23,3,832,glass('c8bfb9',.13),-712,field)
section('02    Absorption • turbulent colours')
# Varying optical densities in several layers. Light-facing surfaces
# scatter a narrow warm band. Keep the far side visible in the return curl.
def dye(name,colors,opacity,rate=1,dark=.76):
 m,t,out=shader('Carmine / '+name)
 v=node(t,'TexCoord',-2260,330).outputs['Generated']
 vec=node(t,'VectorMath',-1990,390);vec.operation='MULTIPLY'
 wire(t,v,vec.inputs[0]);wire(t,(1.28,1.04,.79),vec.inputs[1])
 pos=variable(t,[(7120,-1.33),(7124,-.868),(7129,-.368),(7137,-.202),(7155,-.073),(7198,.029),(7281,.045),(7307,.09),(7373,.236)],'Time / curl',-1990,-160)
 n=node(t,'TexNoise',-1700,500);n.noise_dimensions='4D'
 wire(t,vec.outputs[0],n.inputs['Vector'])
 wire(t,pos,n.inputs['W'])
 for key0,q in [('Scale',3.1*rate),('Roughness',.54),('Detail',4.1),('Distortion',.74)]:n.inputs[key0].default_value=q
 n2=node(t,'LayerWeight',-1620,-155);n2.inputs[0].default_value=.36
 q=mathnode(t,'MULTIPLY',n2.outputs['Facing'],.27,-1400,-19)
 den=mathnode(t,'ADD',n.outputs['Fac'],q,-1150,390)
 shade=mixlist(t,den,[(u,v0) for u,v0 in zip((.18,.392,.479,.538,.611,.71,.845,.98),colors)],-886,630)
 dense=variable(t,[(7120,.91),(7125,.958),(7129,.918),(7135,.737),(7142,.43),(7153,.227),(7171,.122),(7198,.113),(7282,.046),(7305,.001)],'Wetness',-858,226)
 dense=mathnode(t,'MULTIPLY',dense,dark,-612,209)
 shade=mix(t,dense,shade,col('070009'),-334,285)
 neg=mixlist(t,den,[(.18,'575757'),(.37,'a3a3a3'),(.464,'bababa'),(.554,'aaaaaa'),(.61,'ebebeb'),(.842,'fefefe'),(.954,'dddddd')],-415,661)
 if name in ('umbra','meniscus'):neg=mix(t,.36,neg,col('efefef'),0,650)
 # Absorb stray light in the shaded side of the upper pool. The apparent
 # column of ink thins rapidly across the glass wall.
 gate=node(t,'TexCoord',-1180,1540).outputs['Window']
 gatex=sep(t,gate,0,-935,1610);gatey=sep(t,gate,1,-935,1270)
 edge=mixlist(t,gatex,[(.26,.06),(.315,.01),(.37,.35),(.438,.96),(.54,.56),(.582,.12),(.654,.25),(.75,.28)],-664,1600)
 h=mixlist(t,gatey,[(.16,.36),(.291,.51),(.387,.75),(.532,.635),(.585,.28),(.767,.91),(.879,.71)],-660,1215)
 zone=mathnode(t,'MULTIPLY',edge,h,-363,1467)
 hot=variable(t,[(7124,.0003),(7127,.007),(7139,.096),(7154,.136),(7177,.213),(7295,.21)],'Subsurface scatter',-359,1050)
 if name in ('falling dye','dissolved','in solution','dispersed'):
  fac=mathnode(t,'MULTIPLY',zone,hot,-133,1080)
  shade=mix(t,fac,shade,col('ff0014'),100,896)
 if name in ('umbra','meniscus'):
  shade=mix(t,.59,shade,col('030003'),340,1260)
 if name in ('dissolved','in solution','meniscus','umbra'):
  cap=mixlist(t,gatey,[(.42,0),(.73,0),(.804,.49),(.89,.82)],-470,1930)
  neg=mix(t,cap,neg,col('686868'),142,1574)
 body=mixlist(t,n.outputs['Fac'],[(.1,.42),(.29,.67),(.41,.973),(.72,.988),(.83,.701),(.9,.83)],-840,-281)
 wet=variable(t,opacity,'Attenuation',-625,-666)
 a=mathnode(t,'MULTIPLY',body,wet,-417,-478)
 wire(t,flip(t,shade,neg),out);lighting(m,t,a)
 return m
scarlet=dye('dissolved',['25000b','86000f','c70419','dc021d','d9001d','b9051d','69000f','32000f'],.83,1.21,1)
bright=dye('in solution',['770010','b00718','d8031b','df0a21','d40122','c90627','9a021b','65000f'],.82,1.05,.951)
syrup=dye('falling dye',['0d0008','320006','5b000d','a60718','ce101d','830616','2f0016','14000c'],.919,1.27,.998)
wine=dye('meniscus',['250009','76001a','370009','21000f','480012','100007','1d0411','0b040d'],.94,.81,.983)
shadow=dye('umbra',['080511','0e030d','14030d','18040f','27041d','120911','1b0f18','080308'],.974,1.93,.62)
smoke=dye('dispersed',['120109','29010f','590813','6a0013','450818','1a0610','190414','200816'],[(7120,.813),(7140,.561),(7156,.334),(7180,.277),(7281,.338),(7314,.635),(7370,.75)],1.73,.987)
rim=dye('surface tension',['000005','6f0015','e4002a','f1033c','e70023','76000f','390011','16000c'],.7,.75,.02)
run('film/vortices.py')
run('film/ink_detail.py')
