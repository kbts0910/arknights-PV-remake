"""A studio tabletop, viewed with a long lens. World Z is up. Sizes and
framing are calibrated with the pass through 04:33.60 as the neutral scale."""
tag(6788,'Medication');tag(6789,'Investment');tag(6876,'Field slip')
s.cycles.samples=80
s.cycles.adaptive_threshold=.014
s.cycles.max_bounces=15
s.cycles.transmission_bounces=13
s.cycles.glossy_bounces=6
s.cycles.sample_clamp_indirect=7
cam.data.type='ORTHO'
alt=radians(10.95)
principal=(1258.42,524.17)
base_y=768
centre=Vector((principal[0],0,(base_y-principal[1])/cos(alt)))
cam.location=centre+Vector((0,-cos(alt),sin(alt)))*5603
cam.rotation_euler=(pi*.5-alt,0,0)
cam.data.shift_x=(960-principal[0])/1920
cam.data.shift_y=(principal[1]-540)/1920
def magnify(f):
 return (1-.001676*(f-6788))/(1-.001676*52)
for f in range(lo,hi+1,3):key(cam.data,'ortho_scale',f,1920/magnify(f))
key(cam.data,'ortho_scale',hi,1920/magnify(hi))
section('01    Bright studio')
haze('aaa9ab')
plane=physical('Table / milk glass','ededf0',.64,spec=.21)
# The white cyclorama rolls into a back-lit wall. Leave the floor near
# the products diffuse, so capsule shadows still come from the softboxes.
ft=plane.node_tree
groundout=ft.nodes['Material Output'];groundout.location=(1518,30)
pt=node(ft,'NewGeometry',-1750,117).outputs['Position']
xx=sep(ft,pt,0,-1560,233);yy=sep(ft,pt,1,-1560,-110)
fall=mathnode(ft,'MULTIPLY',yy,.000594,-1330,-274,True)
wx=mathnode(ft,'MULTIPLY',xx,.000521,-1326,194,True)
base=mixlist(ft,wx,[(0,'ffffff'),(.31,'ffffff'),(.5,'fcfcfd'),(.74,'f1f3f6'),(1,'f1f2f5')],-1076,248)
right=mixlist(ft,wx,[(0,1),(.45,1),(.57,.866),(.68,.23),(.79,0),(1,0)],-1067,637)
away=mixlist(ft,fall,[(0,0),(.146,0),(.31,.166),(.5,.76),(.76,1),(1,1)],-1067,-238)
light=mathnode(ft,'MAXIMUM',away,right,-716,-44)
glow=node(ft,'Emission',629,827);wire(ft,base,glow.inputs[0])
mixer=node(ft,'MixShader',1048,148)
wire(ft,light,mixer.inputs[0]);wire(ft,groundout.inputs[0].links[0].from_socket,mixer.inputs[1])
wire(ft,glow.outputs[0],mixer.inputs[2]);wire(ft,mixer.outputs[0],groundout.inputs[0])
tile('Ground',1000,0,32000,32000,plane,0)
target=(1286,32,240)
softbox('Overcast key',(80,618,1638),target,1733,1904,22200000,'fff9f8')
softbox('Window / left',(32,-606,765),target,943,1290,14800000,'fffdf7')
softbox('Bounce / floor',(743,-1210,260),(1350,-310,183),402,216,1560000,'fffcfa')
softbox('Skylight',(1700,1000,2546),target,1600,1200,2150000,'eaefff')
softbox('Window strip',(435,-382,435),target,344,631,1310000,'fffefa')
softbox('Return / right',(3113,-350,779),target,296,838,127000,'fafafa')
flag('Darkroom / right',(3024,569,329),target,969,1540,'3e3f48',.74)
flag('Front flag',(1849,-2013,811),target,851,1241,'36323a',.8)
flag('Soft key return',(259,-821,443),target,280,1430,'fffaf6',2.2)
section('02    Amber / stock')
amber_pet=enamel('PET / amber','eaccc5',.052,1.496,'ffd7c6',11)
amber_edge=enamel('PET / thread','e1c5b7',.063,1.523,'e9d3c6',11)
polypropylene=physical('Childproof cap','fafafb',.32,0,.064,.364)
forface=physical('Cap grain','f4f4f5',.36,.0,.025,.25)
yellow=physical('Gelatin / daylight','ffdc3c',.19,0,.485,.57)
yellow2=physical('Gelatin / join','ffce38',.18,0,.49,.55)
orange=physical('Gelatin / amber','f4a42d',.26,0,.361,.49)
orange2=physical('Gelatin / inner','f6b442',.27,0,.341,.45)
def capsule(p,x,y,z,axis,scale=1,pale=False):
 u=26.4;l=47.4
 prof=[]
 for i in range(11):
  a=i*pi/20
  prof.append((.055+u*sin(a),-l-u*cos(a),0))
 prof+= [(u,-1.33,0),(u,-.64,0),(u+.33,-.3,1),(u+.34,.36,1),(u+.17,.82,1),(u+.17,2.13,1)]
 for i in range(11):
  a=i*pi/20
  prof.append((.055+(u+.17)*cos(a),l+(u+.17)*sin(a),1))
 specs=[yellow,yellow2] if pale else [orange,orange2]
 o=spin_mesh('Capsule',prof,specs,p,(x,y,z),n=48)
 o.scale=(scale,)*3;o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(axis).to_track_quat('Z','Y')
 return o
run('film/medicine_print.py')
def bottle(label,x,y,r0,shoulder,rim,top,lying=False):
 p=group(label,0,0);p.location=(x,y,0)
 R=r0;D=shoulder;a0=.68*R;H=rim
 # Exterior rises, turns through the neck and returns down the interior wall.
 profile=[(.01,5),(R-28,5),(R-18,1.1),(R-11,.75),(R-6,1.75),(R-2,5),(R,10),(R,D-31),
 (R-.3,D-14),(R-1.54,D-9),(R-4,D-4),(R-10,D),(R-19,D+3),(a0+12,D+7),(a0+5,D+10),(a0+.4,D+17),(a0,D+21),
 (a0,H-5),(a0-.42,H-2),(a0-1.8,H),(a0-4.1,H),(a0-6.83,H-2),(a0-7.4,H-5),(a0-7.4,D+22),(a0-5.8,D+15),
 (a0,D+6),(a0+14,D+.91),(R-22,D-3),(R-12,D-7),(R-6,D-14),(R-5.8,18.7),(R-8.8,13),(R-18,11.2),(.01,11)]
 spin_mesh('Amber moulding',profile,amber_pet,p,n=144)
 if lying:
  for i,z in enumerate([D+20,H-41,H-25,H-8]):
   add=8 if not i else 4
   spin_mesh('Screw bead',[(a0-.38,z-3),(a0+add-2,z-3),(a0+add,z-1),(a0+add,z+2),(a0+add-2,z+3),(a0-.38,z+3)],amber_edge,p,n=96)
 else:
  lip=160 if R>135 else 148
  rr=134.6 if R>135 else 123.57
  v=top
  spin_mesh('Safety rim',[(.06,D+8),(lip-12,D+8),(lip-5,D+9),(lip,D+14),(lip,D+22),(lip-4,D+26),(lip-12,D+28),(rr,D+29),(rr-8,D+31),(.06,D+31)],polypropylene,p,n=121)
  spin_mesh('Closure',[(.08,D+20),(rr-5,D+20),(rr-4,D+28),(rr-4,v-30),(rr-1,v-28),(rr-1,v-23),(rr-11,v-21),(rr-13,v-14),(rr-12,v-9),(rr-14,v-7),(rr-17,v-6),(rr-17,v-2),(rr-20,v),(rr-23,v),(.5,v),(.035,v)],polypropylene,p,n=121)
  knurled('Screw cap / grip',p,rr,D+26,v-24,1.08,39,forface)
 return p
section('03    Tall jar')
large=bottle('Tall jar',1627,12,145.4,489,582,615)
ticket(large,145.4,81,404,-1.035,0,3.91)
section('04    Short jar')
small=bottle('Short jar',1328,69,120.42,396,484,517)
ticket(small,120.42,67,332.7,-1.03,0,3.96)
section('05    Open jar')
spilled=bottle('Open jar',1024,14,120,422,537,0,True)
spilled.location.z=120.38
spilled.rotation_mode='QUATERNION';spilled.rotation_quaternion=Vector((.518,-.855,-.004)).to_track_quat('Z','Y')
ticket(spilled,120,73,351,-1.38,-217,4.41)
section('06    Tablets / stock')
def inside(p,ring,z0,n,phase,scale):
 for i in range(n):
  a=phase+i*tau/n
  h=sin(4.83*i+phase*7.1)*.234
  capsule(p,ring*cos(a),ring*sin(a),z0+6.2*sin(4.17*i+phase*7.2),(-sin(a),cos(a),h),scale)
for flask,rad,h0,n,sc in [(large,88,489,5,.762),(small,69,396,4,.672)]:
 for layer in range(3):
  inside(flask,rad,34+layer*46,n,.683*layer,n/5*.069+sc)
  capsule(flask,0,0,36+layer*46,(1,.03*layer,.24),sc*.85)
 for layer in range(3):
  inside(flask,rad,h0-21-layer*45,n,.884+layer*.641,sc*1.017)
 capsule(flask,5,0,h0-11,(1,.151,.22),sc*1.02)
capsule(spilled,-5,-26,522,(.21,-.252,1),.94)
capsule(spilled,-54,-49,467,(.23,-.078,1),.79)
capsule(spilled,23,-49,421,(-.122,.128,1),.9)
section('07    Loose capsules')
pills_floor=[]
for x,y,a in [(1244,867,46),(1447,846,-16.1),(1507,836,-12.3)]:
 pills_floor.append((x,(base_y-y-26.61*cos(alt))/sin(alt),a))
 capsule(None,x,(base_y-y-26.61*cos(alt))/sin(alt),26.65,(cos(radians(a)),sin(radians(a)),0),1,True)
run('film/contact.py')
section('08    Type card')
q=group('Locked title',p=cam)
for f in range(lo,hi+1,3):
 k=1/magnify(f)
 key(q,'location',f,(-principal[0]*k,principal[1]*k,-200))
 size(q,f,k)
letterbox(144,147,q,1)
text('INVESTED BY RHINE LAB, LLC.',114.74,499.31,405,25.35,'020202',1,q,'Bold',[6789,6790,6790,6791,6792,6793,6793,6794,6794,6795,6795,6795,6796,6797,6798,6799,6800,6801,6802,6803,6804,6805,6806,6807,6808,6809,6811,6811])
dash=plate('Dash',114.27,479,39.11,9.91,'020202',1,q)
for f,amount in [(6788,0),(6789,.143),(6790,.79),(6791,1)]:size(dash,f,amount,1,1)
primary(q)
