"""Haydn test vials. Ribbed closures, necks, double shells, and liquid menisci."""
tag(lo,'Project record');tag(6647,'Haydn');tag(6715,'Columbia')
section('01    The bench / parallax')
focus=3850
cam.data.lens=focus*36/1920
for f,k,cx,cy in [(6636,1.123,951,124),(6675,1.06,945,149),(6713,1,944,173),(6751,.946,947,193),(6787,.902,955,210)]:
 vx=1242;vy=261
 cam.data.shift_x=(960-vx)/1920;cam.data.shift_y=(vy-540)/1920
 shift(cam,f,944+(vx-cx)/k,173+(vy-cy)/k,focus/k)
 gate_motion.append((f,focus,cam.data.shift_x,cam.data.shift_y))
# Wide emissive ground with a satin reflection. The reflection is traced,
# including the undersides of the closures in the rear rows.
haze('e5ded5')
ground,t,out=texture_nodes('Ivory / polished bench','eae9e6')
mirror=node(t,'BsdfAnisotropic',-39,221);mirror.inputs['Roughness'].default_value=.195
milk=node(t,'Emission',-30,-118);wire(t,col('ebe9e5'),milk.inputs[0])
both=node(t,'MixShader',312,17);wire(t,.087,both.inputs[0])
wire(t,milk.outputs[0],both.inputs[1]);wire(t,mirror.outputs[0],both.inputs[2]);wire(t,both.outputs[0],out.inputs[0])
ground_plane=tile('Polished ivory',960,934,21000,21000,ground,-900)
ground_plane.rotation_euler.x=pi/2
sky=gradient('Daylight white',[(0,'eae7e5'),(.25,'f4f3f1'),(.51,'f2f1ef'),(.75,'eceae7'),(1,'eceae7')])
plate('Sweep',-7700,-1620,16800,4160,sky,-6900)
section('02    Striplights & flags')
toward=(931,-517,-522)
for xyz,w,h,color,amount in [((-1255,-387,390),1088,3764,'fffdf8',3.96),((2874,180,-1720),1624,3060,'fffdf8',1.42),((1240,-94,2426),924,2256,'aa9c86',.589),((239,-40,2110),624,2410,'fff8f4',1.8),((2137,-281,2110),490,2410,'c9bda2',.643),((2472,-77,1186),90,1990,'fff9fc',3.64)]:
 flag('Softbox / return',xyz,toward,w,h,color,amount)
softbox('Left window',(-1281,543,1125),toward,1162,3503,12500000,'fffaf9')
softbox('Backlight',(1556,1535,-2246),toward,2332,3540,21000000,'fff4dd')
section('03    Master vial / linked stock')
prototype=C
shell=enamel('Thin wall / borosilicate','fffefe',.019,1.34,'fffefd',8)
fluid=enamel('Solution / warm','fefbf5',.024,1.012,'fffffe',6)
# A brushed highlight inside the filled portion softens the caustics.
tt=fluid.node_tree;out0=tt.nodes['Material Output'];out0.location=(1670,50)
objcoord=node(tt,'TexCoord',-1584,1096).outputs['Generated']
axis=sep(tt,objcoord,2,-1259,993)
falloff=mixlist(tt,axis,[(0,.017),(.095,.211),(.38,.323),(.81,.46),(.92,.597),(1,.386)],-1074,981)
proj=node(tt,'VectorMath',-1260,1504);proj.operation='MULTIPLY'
wire(tt,objcoord,proj.inputs[0]);proj.inputs[1].default_value=(1,1,.004)
uneven=node(tt,'TexNoise',-978,1508)
wire(tt,proj.outputs[0],uneven.inputs[0])
uneven.inputs['Scale'].default_value=36.31;uneven.inputs['Detail'].default_value=1.51;uneven.inputs['Roughness'].default_value=.32
high=mixlist(tt,uneven.outputs['Fac'],[(0,'dbbe8e'),(.473,'ece0c5'),(.65,'f6eacf'),(.86,'fff9ef'),(1,'fffaf1')],-627,1412)
color=mix(tt,axis,col('fdfaf4'),high,-257,1241)
emit=node(tt,'Emission',258,1105);wire(tt,color,emit.inputs[0])
fac=mathnode(tt,'LESS_THAN',tt.nodes['Light Path'].outputs['Ray Depth'],3,238,768)
blend=mathnode(tt,'MULTIPLY',falloff,fac,522,888)
haze0=node(tt,'MixShader',1149,102)
wire(tt,blend,haze0.inputs[0]);wire(tt,out0.inputs[0].links[0].from_socket,haze0.inputs[1]);wire(tt,emit.outputs[0],haze0.inputs[2]);wire(tt,haze0.outputs[0],out0.inputs[0])
collar=physical('Insert / aluminium','d1bdab',.22,.76,.12)
cap_rib=physical('Test cap / resin','ae9b88',.334,.182,.22)
topcoat=physical('Satin upper lip','beac98',.286,.32,.093)
shape=[(.04,2),(38,2),(44.5,1.1),(54.3,1.1),(58.9,2.6),(62.57,7.2),(64.42,13.6),(64.42,609),(64.2,619),(63,625),(60.43,631),(55,636),(47,639),(43,644),(42,648),(43.4,651),(50.7,652),(54.6,655),(56,660),(55.98,674),(54.2,679),(50.7,682),(43.3,684),(40.1,687),(40,708),(37,708),(37,684),(40.2,678),(47,674),(49.3,672),(49.3,659),(46.4,657),(40.8,657),(37,651),(37,639),(44.6,635),(53,631),(58.4,626),(60.8,618),(60.8,19.4),(60.03,15.26),(55.5,12.1),(51.4,11.24),(36.43,11.24),(.04,11.28)]
spin_mesh('Ampoule / glass',shape,shell,n=112)
spin_mesh('Meniscus',[(.1,11.8),(51,11.8),(56,13),(60.12,17.4),(60.4,616.4),(59.8,622),(58,621.7),(56,618),(52,616.88),(.1,616.88)],fluid,n=96)
spin_mesh('Stopper',[(29,678),(39,678),(39,687),(40,688),(40,701),(46,703),(46,714),(28,714)],collar,n=96)
spin_mesh('Base / cap',[(.06,698.6),(48.53,698.6),(53,699.7),(54.3,701),(54.3,704),(51,709),(51,756),(54,756),(54,758),(52,760),(.06,760)],topcoat,n=112)
knurled('Cap / 36 grips',None,54.28,703.2,757.9,3.92,35,cap_rib)
for a0 in [-2,0,2]:
 spin_mesh('Lip / thread',[(39,692+a0),(40.9,692+a0),(41.13,693+a0),(40,693.5+a0)],shell,n=64)
s.collection.children.unlink(prototype)
section('04    Inventory / deep rows')
for j in range(8):
 for i in range(-6,6):
  o=group('Lab vial / %d.%d'%(i,j),944+409.6*i,934,-412*j)
  o.instance_type='COLLECTION';o.instance_collection=prototype
  o.rotation_euler.x=-pi/2
section('05     Translucent screens / atmospheric falloff')
for j,amount in enumerate([.125,.113,.135,.123,.096,.092,.089]):
 o=plate('Opal sheet',-3800,-1776,9800,6100,glass('ffffff',amount),-201-j*412)
 o.visible_glossy=False;o.visible_diffuse=False;o.visible_shadow=False
q=film_gate()
ty=glass('110c0b',[(6645,0),(6650,.347),(6654,.779),(6659,1)],'Pharmaceuticals')
text('HAYDN PHARMACEUTICALS',158.8,551.05,416.43,21.63,ty,0,q,'Corner',tracking=.15)
primary(q)
