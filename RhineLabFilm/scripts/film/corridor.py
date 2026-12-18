"""Trimounts HQ. Off-axis perspective, moving camera, reflective floor and faceted gate."""
s['view_frame']=1400
tag(1310,'Arrival');tag(1323,'Parallax')
s.cycles.max_bounces=2;s.cycles.glossy_bounces=2
haze('e4ded8');shutter(.45)
cx,cy,D=755.,350.,968.
def position(x,y,t):
 return (cx+(x-cx)*t,-cy-(y-cy)*t,D*(1-t))
lens(cx,cy,D,1100)
cam.data.clip_start=.5
# 1100 x 618.75 design gate. The wall, the door and the return are on
# separate depth planes, measured from independent vertical reveals.
for f,dx in [(1310,-4.1),(1325,0),(1384,15.5),(1488,42.5)]:
 key(cam,'location',f,(cx+dx,-cy,D))
cam.data.shift_x=(550-cx)/1100;cam.data.shift_y=(cy-309.375)/1100
# A separate close focus and overscan are necessary for the cut-in:
# the first frame shows only a small portion of the wall plaque.
from timeline import FOYER_FOLDS
def framing(f,v,x0,y0):
 key(cam.data,'lens',f,D*36/1100*v)
 key(cam.data,'shift_x',f,(550-cx)/1100*v-x0/1920)
 key(cam.data,'shift_y',f,(cy-309.375)/1100*v+y0/1920)
for f,v in [(1309.5,7.2),(1310,4.895),(1310.5,2.59)]:
 framing(f,v,65-59.5*v,32-45.29*v)
framing(1310.75,.633,20,21.8)
for f,(left,right,top,bottom) in enumerate(FOYER_FOLDS,1311):
 framing(f,(right-left+1)/1920,(right+left-1919)*.5,(bottom+top-1079)*.5)
framing(1326,1,0,0)
for f,a in [(1310,.014),(1311,.167),(1313,.151),(1322,.26),(1326,.24)]:key(r,'motion_blur_shutter',f,a)
def quad(name,points,c,texcoord=None):
 me=mesh(name,[position(*v) for v in points],[(0,3,2,1)],paint(c))
 layer=me.data.uv_layers.new(name='Local coating')
 uv=texcoord or [(0,1),(1,1),(1,0),(0,0)]
 for l in me.data.loops:layer.data[l.index].uv=uv[l.vertex_index]
 return me
def panel(name,x,y,w,h,depth,c):
 return quad(name,[(x,y,depth),(x+w,y,depth),(x+w,y+h,depth),(x,y+h,depth)],c)
def bar(name,a,b,w,c,dz=.1):
 x0,y0,z0=position(*a);x1,y1,z1=position(*b)
 return stroke(name,[(x0,-y0,z0),(x1,-y1,z1)],c,w,dz)
def steel(name,file,alpha=1):
 return tex(name,'surfaces/'+file+'.png',True,alpha,uv=True)
chrome=steel('Anodized metal','chrome');nickel=steel('Brushed nickel','nickel')
carbon=steel('Dark stainless','carbon')
snow='fffdfa';dark='554c47'
section('01    Diffused light & adjacent laboratory')
quad('Satin glass',[(-282,-2,1.46),(626,-2,1.46),(626,658,1.46),(-282,658,1.46)],steel('Frosted reflection','satin'),[(0,1),(.873,1),(.873,0),(0,0)])
panel('End wall',567,18,505,463,2.09,'f0ece9')
panel('End / light',698,262,203,103,2.035,gradient('Exit reveal',[(0,'f0ede8'),(.85,'f7f3ed'),(1,'d3cbc4')]))
for j,x in enumerate([701,820,881]):
 panel('Partition',x-3,256,5,115,2-j*.12,gradient('Steel',[(0,'9b8f85'),(.4,'dfd8d2'),(.61,'faf7f1'),(1,'b8aea8')],0))
 panel('Upright',x+2,261,1.3,108,1.99-j*.12,snow)
panel('Inset',745,288,30,81,1.97,gradient('Inner recess',[(0,'e8e4dd'),(.95,'f8f4ee'),(1,'c9bfb5')]))
for x in (745,774):panel('Inset seal',x,289,1.1,80,1.96,'efeae7')
panel('Base rail',653,365,321,5,1.91,chrome)
panel('Lower base rail',660,370,308,1.3,1.86,'9b9086')
quad('Upper landing',[(688,371,1.83),(879,371,1.83),(896,391,1.235),(642,391,1.235)],'f2efeb')
for x,X in [(690,643),(699,694),(819,834),(834,887)]:
 quad('Landing reflection',[(x,371,1.82),(x+6,371,1.82),(X+11,390,1.23),(X,390,1.23)],chrome)
quad('Side wall',[(627,237,1.043),(704,261,1.80),(704,371,1.8),(627,394,1.043)],gradient('Anteroom reflection',[(0,'cac4bd'),(.45,'d5cfc9'),(.86,'e6e2db'),(1,'bdb6ae')],0))
# Opposite doorway reflected in the right-hand glass partition.
quad('Return / exit',[(909,111,1.57),(1303,111,1.57),(1303,448,1.57),(909,448,1.57)],steel('Inner lobby','foyer'))
section('02    Polished stone / five risers')
stone=steel('Quartz • brushed nosing','travertine')
levels=[384.31,394.78,406.76,418.02,430.1,441.75]
for j,(y,end) in enumerate(zip(levels,levels[1:])):
 f=j/5;x=647.4-9.7*f;x1=882.5+13.77*f;t=1.22-.208*f
 pitch=1.27+f*1.41
 # The polished riser returns a tall band of light at the bottom.
 quad('Riser',[(x,y,t),(x1,y+pitch,t),(x1+2.86,end+pitch+.36,t-.042),(x-2.03,end+.14,t-.042)],stone,[(0,1),(.987,1),(.987-j*.015,.013),(j*.015,.013)])
 for off,c,w in [(.14,'827974',.78),(end-y-2.57,'fffdf6',1.17),(end-y-1.45,'f9f6f1',.92)]:
  bar('Step nosing',(x,y+off,t-.045),(x1,y+pitch+off,t-.045),w,c)
 for k in range(3):
  a=randomizer.uniform(.06,.24)
  left=x+a*228;offset=randomizer.uniform(3.5,7.74)
  bar('Stone / grain',(left,y+offset,t-.047),(left+randomizer.uniform(27,145),y+offset+.64,t-.047),.354,glass('f7f3ef',.38))
bar('Last tread',(637,442,1.005),(897,444.3,1.005),3.72,'c1b9b3')
bar('Last tread / inset',(637,443.3,1.002),(897,446.1,1.002),1.37,'fdf9f4')
for x0,x1,side in [(648,638,-1),(882,896,1)]:
 bar('Stair / light strip',(x0,383,1.2),(x1,444+2*side,.989),1.66,'f9f5ef')
 bar('Stair / gasket',(x0+1.6*side,381,1.2),(x1+1.7*side,445+2*side,.988),1.14,'635953')
 bar('Stair / bead',(x0+4.7*side,381,1.2),(x1+7.9*side,445+2*side,.988),2.13,'d0c9c0')
bar('Threshold',(635,444,.986),(897,446.5,.986),1.83,'675e58')
bar('Threshold / silver',(635,445,.98),(897,447.8,.98),.83,'f5f0e9')
section('03    Reflective floor')
def mirror(name,base,weight,rough):
 m,t,out=shader(name,base)
 e=t.nodes.get('Emission');surf=t.nodes.get('Material Output')
 spec=node(t,'BsdfAnisotropic',395,-248);spec.inputs['Roughness'].default_value=rough;spec.inputs['Color'].default_value=col('fffdfd')
 both=node(t,'MixShader',886,0);surf.location=(1111,30)
 wire(t,weight,both.inputs[0]);wire(t,e.outputs[0],both.inputs[1]);wire(t,spec.outputs[0],both.inputs[2]);wire(t,both.outputs[0],surf.inputs[0]);return m
floor=mirror('Limestone / clear lacquer','f2eee9',.774,.083)
# The reflected image extends further into the building than the
# cropped camera view. Complete those claddings for indirect rays.
def reflected(*args):
 pane=panel(*args)
 pane.visible_camera=False;pane.visible_diffuse=False
 return pane
reflected('Opposite light wall',650,9,242,375,1.685,gradient('Polished atrium',[(0,'f6f3ee'),(.276,'f2eee8'),(.533,'f1eee7'),(.646,'eeeae4'),(1,'c4beb9')]))
for x in (696,827):
 reflected('Distant jamb',x-6.44,-20,13.2,366,1.67,gradient('Jamb / glass',[(0,'cfc5bc'),(.21,'aca296'),(.66,'938a82'),(.85,'746d66'),(1,'d6cec6')],0))
 reflected('Reflective seam',x-5,101,1.15,269,1.658,'fdf8f1')
reflected('Inside passage light',746,116,33,232,1.653,'eeeae4')
for x in (746,779):reflected('Recess',x,120,.86,217,1.648,'cac6c2')
for x,t in [(618,1.106),(883,1.155),(914,1.062)]:
 reflected('Stretched glass return',x,4,12,377,t,gradient('Stile / reflection',[(0,'f5f1eb'),(.15,'e8e3db'),(.44,'b3a89f'),(.85,'ccc4bc'),(1,'efe8df')],0))
for x in (661,825):
 reflected('Long reflection',x,18,4.63,319,1.531,'dbd4cc')
# Physically level floor, receiving a true second ray of the set.
quad('Ground',[(612,445,1.003),(1060,445,1.003),(8403,2725,.04),(-2829,2725,.04)],floor)
for j,t in enumerate([.381,.438,.50,.573,.651,.768,.875]):
 xx=cx-72/t
 bar('Amber walk light',(xx-3/t,cy+94.7/t,t),(xx+3/t,cy+94.7/t,t),1.0,'ffdc97')
for x in (666,590):
 quad('Light inlet',[(x,465,.817),(x+9,465,.817),(x+3,471,.779),(x-8,471,.779)],'f8cd92')
for j,x in enumerate((617,620,623,921,925)):
 dx=x-cx
 bar('Linear luminaire',(x,443,.994),(cx+dx/.18,cy+94/.18,.18),(.516 if j!=1 else .97),snow if j in (0,1,3) else 'aca097')
# Sloping guide reflection sits just above the lacquer, diffused in finishing.
for a,x1,x2 in [(0,623,459),(1,922,1092)]:
 quad('Faint amber reflection',[(x1,470,.77),(x1+3,470,.77),(x2+13,619,.349),(x2,619,.349)],glass('d98953',.267 if not a else .768))
section('04    Ceiling / service rail')
# The top plate, bevel, reveal and floating ceiling have different
# extents and lie at different depths as the camera dolly moves.
quad('Front canopy',[(425,-57,.403),(1116,-89,.403),(1024,64,.524),(522,87,.524)],steel('Glass canopy / amber return','canopy'),[(-.126,1),(1.104,1),(.989,0),(.004,0)])
quad('Front black reveal',[(536,87,.526),(1006,66,.526),(1006,83,.526),(536,103,.526)],carbon)
quad('Front light',[(522,85,.519),(1024,62,.519),(1024,64,.506),(522,87,.506)],'f7f1ee')
quad('Service soffit',[(525,86,.53),(1018,65,.53),(929,194,.864),(606,205,.864)],steel('Service / clear glass','soffit'),[(0,1),(1,1),(.881,0),(.124,0)])
quad('Second reveal',[(625,125,.565),(907,115,.565),(907,124,.565),(625,135,.565)],gradient('Black glazing',[(0,'4c4345'),(.4,'372e30'),(.86,'706a6b'),(1,'b3aca7')]))
quad('Glare',[(625,125,.56),(907,115,.56),(907,124,.56),(625,135,.56)],gradient('Brushed glints',[(0,'6e6562'),(.142,'d1c7bf'),(.24,'9a6e58'),(.47,'504747'),(1,'2a2425')],0,.49))
for a0,x,ky,ky1,level in [(576,953,148,134,.627),(608,931,178,166,.751),(648,902,189,178,.819),(611,919,201,191,.856)]:
 bar('Expansion joint',(a0,ky,level),(x,ky1,level),.671,'bdb5b0' if ky!=148 else '5c5350')
 bar('Light line',(a0,ky-.86,level),(x,ky1-.86,level),.415,'f8f3ee')
for x in (577,623,905,944):
 bar('Upright',(x,98 if x<700 else 84,.524),(x+4 if x<700 else x-4,147 if x<700 else 136,.624),.558,glass('706664',.36))
quad('Beyond the gate',[(620,225,1.103),(911,220,1.103),(861,264,1.68),(691,266,1.68)],gradient('Remote soffit',[(0,'b3aaa2'),(.15,'c1b8b0'),(.48,'ede7e1'),(.78,'dad2ca'),(1,'a89e97')],0))
for j in range(7):
 y=224+j*6.73;t=1.096+.077*j
 bar('Louvre',(627+j*8,y,t),(915-j*6,y-1,t),1.1,'8b827c' if j>=4 else 'a59c95')
 bar('Louvre light',(627+j*8,y+1,t),(915-j*6,y-.26,t),1.1,'fdf8f1')
for x0,x1 in ((646,701),(659,704),(890,823),(895,826)):
 bar('Recessed lamp',(x0,236,1.036),(x1,277,1.54),1.68,'fdfaf4')
section('05    Mirrored threshold')
run('film/vestibule.py')
section('06    Side elevations / glass')
# Sloping returns painted in the same measured camera gate.
for pts,c in [
 ([(236,-28,.245),(355,-28,.316),(607,204,.912),(607,218,.912)],gradient('Bright cove',[(0,'f9f4ee'),(.21,'fffaf2'),(.45,'f7f3ec'),(.622,'b3aca6'),(.824,'736d6a'),(1,'a09994')],1,.562)),
]:
 quad('Channel',pts,c)
for a,b0 in [((608,205,.896),(77,-289,.196))]:
 bar('LED diffusion',a,b0,2.75,'fffefe')
for x,d,y in [(341,.361,501),(511,.592,439),(583,.83,412)]:
 bar('Wall joint',(x,-55,d),(x,y,d),.484,'392f26')
 bar('Wall joint / enamel',(x-2,-55,d),(x-2,y,d),.261,'f8f4ed')
for j in (0,1):
 a,b0=(607,-1033) if j==0 else (921,2702)
 quad('Amber rail',[(a,420+j*11,.948),(a,425.5+j*11,.948),(b0,1223+j*153,.077),(b0,1165+j*151,.077)],gradient('Wall / sodium',[(0,'d2b6af'),(.43,'cc8860'),(.56,'ce7824'),(.721,'b5600a'),(1,'a95305')] if j==0 else [(0,'ffdb47'),(.31,'fabc32'),(.54,'e19426'),(.79,'da882b'),(1,'eebe77')],2))
 bar('Grazing amber light',(a,420+j*11,.948),(b0,1165+j*151,.077),.53 if not j else 2.16,gradient('Filament',[(0,'d3b1a8'),(.43,'d6a682'),(.54,'f8b732'),(.72,'ffdd61'),(1,'fff4bd')],2) if not j else 'ffda4a')
x0,y0,zt=point(1807,832,.521)
for x in (0,7):
 bar('Lug / spring',(x0+x,y0+2,zt),(x0+x,y0+33,zt),.54,glass('79716e',.492))
bar('Plastic clip',(x0-.6,y0+1,zt),(x0+9,y0+6,zt),2.41,glass('9d6947',.418))
bar('Plastic clip',(x0-1,y0+3,zt),(x0+11,y0+6.5,zt),.59,glass('fff9f1',.643))
# The laminated edges also appear on the polished floor.
panel('Reflected door stile',603,225,26,225,.973,steel('Trim reflection','chrome',.37))
# Suspended orange double-ring metal seal on the return wall.
mark=group('Wall seal')
mark.location=position(559,300,.72);mark.rotation_euler.y=radians(90)
logo('Rhine / brass',0,0,103.8,'ab5610',0,mark).scale.z=.036
logo('Rhine / illuminated bevel',-1.9,-.6,104.2,gradient('Brass / reflected door',[(0,'bd6c2d'),(.16,'c67737'),(.48,'e0af7e'),(.74,'ad5510'),(1,'cf8142')],1),1.13,mark).scale.z=.011
logo('Rhine / highlight',-2.5,-.8,104.2,'ffe6ac',1.6,mark,thick=3.4).scale.z=.01
logo('Glazing',-.4,-.15,105,glass('c09772',.226),4.6,mark,thick=26).scale.z=.009
bar('Small locator',(548,347,.72),(548,353,.72),.81,dark)
# The seam rises above the reflective glass. Keep its two filaments
# visible through the canopy's lower return at the door's parallax rate.
for x,k,c in [(939,1.64,'f4c128'),(938,.473,'ffe454')]:
 rod=bar('Entrance / yellow line',(x,153,.493),(x+2,453,.493),k,c)
 for f,dx in [(1310,-4.1),(1325,0),(1384,15.5),(1488,42.5)]:
  shift(rod,f,dx*(1-.493/.786),0)
# The extension beyond the door is visible in the reflection.
reflected('Distant tracer',940,0,2,354,.79,'edbb4e')
for x,k in ((941.5,1.22),(940.2,.85)):
 ray=bar('Door / sodium reflection',(x,448,.407),(x+1.33,639,.268),k,gradient('Sodium lamp / falloff',[(0,'d0bfae'),(.39,'d6a967'),(.86,'e99f37'),(1,'f1b840')],1,.583))
 for f,dx in [(1310,-4.1),(1325,0),(1384,15.5),(1488,42.5)]:
  shift(ray,f,dx*.527,0)
panel('Return / roof',925,54,485,140,1.51,nickel)
panel('Return / motor',1041,59,364,19,.752,carbon)
panel('Doorway / glint',946,215,21,150,1.28,glass('fff9ed',.22))
# Two edge-lit grips. A long central slice refracts the uprights.
# All vertices are on their own depth planes, including the rear bevel.
def grip(name,vertices,t,d,k=.64):
 pts=[(x,y,t+.006*j/len(vertices)) for j,(x,y) in enumerate(vertices)]
 geom=mesh(name,[position(*p) for p in pts],[list(reversed(range(len(pts))))],paint(d))
 for a,b0 in zip(pts,pts[1:]+pts[:1]):
  bar('Chamfer',a,b0,k,'fffdf6')
 return geom
edge=gradient('Glass / bulb',[(0,'aba39d'),(.14,'c0bbb6'),(.65,'e3dfd9'),(.92,'c6beb4'),(1,'9d958e')],0,.87)
grip('Handle / inner',[(1025,216),(1040,211),(1040,297),(1025,301)],.474,edge,.45)
grip('Handle / narrow grip',[(1040,211),(1068,211),(1068,297),(1040,297)],.474,gradient('Soda glass',[(0,'b6afa9'),(.25,'bbb5b0'),(1,'f0ebe6')],0,.84),.49)
grip('Handle / stem',[(1066,130),(1093,110),(1097,139),(1097,347),(1094,383),(1070,380),(1066,347)],.458,gradient('Tinted carborundum',[(0,'a59a91'),(.37,'d0c9c1'),(.52,'e9e3dd'),(.83,'e8e1d9'),(1,'c3bab1')],0,.836),.54)
grip('Handle / end facet',[(1066,130),(1093,110),(1097,140),(1066,140)],.454,edge,.31)
grip('Handle / base facet',[(1066,347),(1097,347),(1094,383),(1070,380)],.455,edge,.31)
for (x,y),(u,v) in zip([(1093,110),(1097,140),(1097,347)],[(1097,140),(1097,347),(1094,383)]):
 bar('Tungsten edge',(x-1,y,.451),(u-1,v,.451),.939,'463d38')
grip('Glass / side return',[(1124,295),(1161,295),(1161,486),(1124,485)],.374,edge,.534)
grip('Glass / side return, bevel',[(1114,299),(1124,295),(1124,485),(1114,480)],.374,edge,.614)
grip('Shelf / end face',[(1126,263),(1168,251),(1168,397),(1126,390)],.371,gradient('Refracted metal',[(0,'c3bcb6'),(.22,'b4ada7'),(.43,'aaa39e'),(.72,'c8c2bc'),(1,'bdb7b2')],0,.972),.562)
grip('Shelf / lit face',[(1168,251),(1356,249),(1356,398),(1168,397)],.371,gradient('Silvered glass',[(0,'b6aea7'),(.21,'c8c2bc'),(.33,'a8a098'),(.36,'ede7de'),(.38,'c3bcb2'),(1,'cfc9c4')],0,.958),.552)
grip('Shelf / bevel A',[(1106,224),(1145,203),(1145,216),(1106,234)],.371,gradient('Facet / end',[(0,'91877f'),(.81,'dad4ce'),(1,'cec7be')],0,.972),.546)
grip('Shelf / bevel B',[(1106,234),(1145,216),(1168,251),(1126,263)],.369,gradient('Bevel B',[(0,'f4eee8'),(.29,'c4bcb4'),(.45,'ede7e0'),(.46,'b0a89f'),(.72,'c7bfb8'),(1,'bab4ad')],1),.53)
grip('Shelf / bevel C',[(1145,203),(1356,201),(1356,214),(1145,216)],.368,gradient('Bevel C',[(0,'c4bcb3'),(.3,'e9e2db'),(.81,'bdb5af'),(1,'c7c0b8')],1),.544)
grip('Shelf / bevel D',[(1145,216),(1356,214),(1356,249),(1168,251)],.367,gradient('Bevel D',[(0,'c4bdb4'),(.57,'d4cfc7'),(.63,'ece8e2'),(.67,'c6bfb6'),(1,'bdb4ad')],1),.527)
grip('Shelf / specular',[(1107,234),(1126,241),(1148,257),(1129,262)],.364,gradient('Facet / light',[(0,'908981'),(.37,'bbb4ac'),(.44,'fffdfa'),(1,'f8f6f2')],0,.965),.35)
for a,b0 in [((1168,261),(1356,259)),((1146,219),(1356,217)),((1168,392),(1356,394)),((1128,262),(1128,391))]:
 bar('Upper arris',(*a,.363),(*b0,.363),.374,'faf6ef')
