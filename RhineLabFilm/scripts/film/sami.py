"""Northern Sami: rotating, physically displaced topography with fixed survey marks."""
import numpy as np
section('04.1    Scientific investigation / topography')
# Decompose the measured homography into the two rotations and three
# scale axes of a tilted stage. Keep the rotating spindle as a third,
# independent control. A positive elevation lifts the dark ridge from
# the reference grid instead of changing the projected coast.
optical=group('Survey / lens axes',p=bench)
gimbal=group('Survey / mounting angles',p=optical)
earth=group('Turntable / bearing',p=gimbal)
optical.rotation_mode=gimbal.rotation_mode='QUATERNION'
prev=None
for f,x,y,a0,a1,a2,a3,h0,h1,turn0 in read('film/survey.json')['perspective']:
 A=(a0+(x-960)*h0,-a2-(y-540)*h0,-film_lens*h0)
 B=(-a1-(x-960)*h1,a3+(y-540)*h1,film_lens*h1)
 stretch=np.column_stack([A,B,(6,247,68)])/256
 u,d,v=np.linalg.svd(stretch)
 if prev is not None:
  sign=np.sign((prev*u).sum(0))
  u*=sign;v*=sign[:,None]
 if np.linalg.det(u)<0:u[:,2]*=-1;v[2,:]*=-1
 assert np.linalg.det(v)>0
 prev=u.copy()
 shift(optical,f,x,y)
 key(optical,'rotation_quaternion',f,Matrix(u.tolist()).to_quaternion())
 key(optical,'scale',f,tuple(d))
 key(gimbal,'rotation_quaternion',f,Matrix(v.tolist()).to_quaternion())
 rot(earth,f,0,0,turn0)
# Independent illuminated reticle: its circles never turn with the map.
platform=group('Survey / orbits',1365,659,0,front)
for f,x,y,k in [(4773,1357,663,.979),(4960,1364,660,1),(5200,1367,660,1.027)]:
 shift(platform,f,x,y);size(platform,f,k)
# Height and pigment are independent, procedurally generated maps.
height=b.data.images.load(str(root/'assets/film/surfaces/height.png'),check_existing=True)
height.colorspace_settings.name='Non-Color'
im=np.empty(len(height.pixels),np.float32);height.pixels.foreach_get(im)
values=im.reshape((height.size[1],height.size[0],4))[::8,::8,0]
n=values.shape[0]
faces_=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)]
pts=[((j/(n-1)-.5)*530,(i/(n-1)-.5)*530,0) for i in range(n) for j in range(n)]
m,t,out=shader('Aerial survey • mineral dyes','bea189')
v=node(t,'TexCoord',-1568,14)
pigment=image(t,'film/surfaces/sami.png',v.outputs['Generated'],-1224,140)
fade=variable(t,[(4770,.037),(4784,.062),(4816,.185),(4846,.466),(4875,.747),(4910,.917),(4951,.946),(5175,1)],'Dissolve',-981,531)
base=mix(t,fade,col('c09a79'),pigment.outputs[0],-398,419)
lamp=variable(t,[(4772,1),(4774,.978),(4775,.842),(4776,.681),(4777,.386),(4778,.039),(4779,0)],'Scanning light',-631,734)
base=mix(t,lamp,base,(1.095,.65,.373,1),-125,571)
def survey_gate(t):
 v=node(t,'TexCoord',-1641,-597)
 y0=sep(t,v.outputs['Window'],1,-1375,-591)
 x0=sep(t,v.outputs['Window'],0,-1388,-348)
 skew=mathnode(t,'MULTIPLY_ADD',x0,.027,-1113,-370)
 skew.node.inputs[2].default_value=-.019
 xy=mathnode(t,'ADD',y0,skew,-935,-390)
 readout=[(4770,433),(4772,509),(4773,545),(4774,582),(4775,627),(4776,675),(4777,724),(4778,783),(4781,948)]
 head=variable(t,[(fr,1-(y+10)/1080) for fr,y in readout],'Reveal',-1154,-760)
 diff=mathnode(t,'SUBTRACT',xy,head,-689,-412)
 return diff,mathnode(t,'MULTIPLY',diff,57,-498,-310,True)
diff,gate=survey_gate(t)
leading=mixlist(t,diff,[(0,1),(.008,.827),(.019,.263),(.041,.06),(.093,0)],-424,-762)
wire(t,mix(t,leading,base,(2.038,1.916,1.246,1)),out)
opacity=mathnode(t,'MULTIPLY',pigment.outputs[1],gate,-135,-277)
lighting(m,t,opacity)
land=mesh('Relief / Northern Sami',pts,faces_,m,earth,(0,0,.41))
basis=land.shape_key_add(name='Flood plain')
elev=land.shape_key_add(name='Survey height',from_mix=False)
vmap=np.array(pts,'float32')
vmap[:,2]=values.ravel()*18.4
elev.data.foreach_set('co',vmap.ravel())
for f,k in [(4775,.071),(4835,.557),(4895,.874),(4960,1)]:key(elev,'value',f,k)
for face in land.data.polygons:face.use_smooth=True
for i,(level,amt) in enumerate([(-2.9,.229),(-5.7,.064)]):
 o=duplicate(land,'Hypsometric tint',earth,(0,0,level))
 k=m.copy();u=k.node_tree
 e=u.nodes['Emission'];cov=e.inputs[1].links[0].from_socket
 q=mathnode(u,'MULTIPLY',cov,amt,134,-606)
 for edge in list(cov.links):
  if edge.to_node!=q.node:wire(u,q,edge.to_socket)
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=k
# The wire grid is projected on a flat plane around the topography.
tracks=[];cross=[]
for ix in range(16):
 x=512*(ix/15-.5)
 tracks.extend([[(-256,x),(256,x)],[(x,-256),(x,256)]])
 for iy in range(16):
  y=512*(iy/15-.5);cross.append([(x-1.07,y,.1),(x+1.07,y,.1)])
def cartography(name,c,opacity):
 m,t,out=shader(name,c)
 delta,expose=survey_gate(t)
 lighting(m,t,mathnode(t,'MULTIPLY',expose,opacity,128,-307))
 return m
strokes('Survey grid',tracks,cartography('Pencil lines','251f1b',.225),.671,-.1,earth)
strokes('Nodes',cross,cartography('Printed crosses','1b1715',.288),1.786,.04,earth)
visibility(earth,(4772,hi))
# The reticle is projected on the near glass, so the contour lines
# continue over the ridge with a constant screen-space stroke width.
for k,(x,y,rad,ry,thick,f0,alpha) in enumerate([(3,3,343,170,1.81,4813,.407),(7,4,385,191,.939,4819,.253),(-9,-85,214,102,.914,4828,.254),(-16,163,116,55,.857,4835,.258)]):
 mount=group('Tracking ring',x,y,1,platform)
 track=glass('191816',alpha)
 arc=orbit('Survey zone',0,0,rad,track,thick,0,mount,aspect=ry/rad,n=245)
 for dt,sz in [(0,.914),(4,.957),(10,.986),(16,1)]:size(mount,f0+dt,sz,sz,1)
 life(arc,f0)
 for j in range(10):
  a=tau*j/10
  v=disc('Registration',cos(a)*rad,sin(a)*ry,1.75,track,.111,mount,aspect=.687,segments=10)
  life(v,f0+1+j//3)
section('04.2    Map / label and pointer')
pin=group('Pin / Northern Sami',1287,647,15,front)
ripple=glass('fffdf9',[(5004,0),(5012,.516),(5029,.793),(5186,.744)])
disc('Location',0,0,33,ripple,1,pin,.395)
orbit('Search zone',0,0,41,ripple,1.5,1.1,pin,.413)
pd=glass('101415',[(5006,0),(5012,.273),(5018,.655),(5026,.893),(5034,.958),(5043,.874),(5056,.947),(5068,.871),(5080,.955),(5152,.967),(5170,.966),(5177,.922)])
ext=[(25*cos(radians(a)),25*sin(radians(a))-42) for a in range(149,397,3)];ext.extend([(19,-24),(0,0),(-19,-24)])
hole=[(10.72*cos(tau*i/42),10.72*sin(tau*i/42)-43) for i in range(42)]
fill('Position',[ext,hole[::-1]],pd,6,pin)
for f,x,y in [(5006,1289,645),(5018,1291,650),(5033,1292,648),(5055,1294,653),(5071,1295,655),(5085,1297,657),(5100,1302,662),(5115,1311,665),(5130,1322,670),(5145,1334,674),(5160,1346,677),(5175,1360,682),(5214,1394,691)]:shift(pin,f,x,y)
visibility(pin,(5006,hi))
# One deformable native text object per font weight. The baselines bend
# continuously in object space; the strings remain editable in Tab mode.
title=group('Meridian',1014,354,4,front)
# The bottom edge changes curvature over the dolly. Each row gives
# frame, left, width, coefficients of y(t) for t=1-u, and horizontal
# compression toward the receding end of the title.
meridian=[
 (4785,1014,318,46.28,28.45,-9.28,426.48,0),
 (4820,1004,312,48.47,26.2,-2.89,426.46,.024),
 (4860,995,307,56.1,15.45,6.58,426.44,.051),
 (4900,986,302,61.64,9.85,12.93,427.09,.078),
 (4960,974,292,69.84,-.53,23.02,428.53,.116),
 (5010,965,284,75.98,-6.32,30.05,430.48,.149),
 (5060,957,274,90.11,-25.33,42.1,432.34,.184),
 (5110,949,264,100.27,-38.29,50.91,434.92,.218),
 (5169,942,252,115.68,-57.66,62.35,438.46,.254),
 (5214,935,243,124,-67,70,442,.291)]
for f,x,w,aa,bb,cc,y,q in meridian:
 shift(title,f,x,y-73.4)
 size(title,f,w/318,1,1)
def latitude(o):
 g,add,start,end=geometry_group('Meridian / '+o.name)
 start.location=(-2200,744);end.location=(1737,431)
 pos=add('GeometryNodeInputPosition',-2180,185)
 xyz=add('ShaderNodeSeparateXYZ',-1951,206);wire(g,pos.outputs[0],xyz.inputs[0])
 def op(kind,a,v,x,y):
  n=add('ShaderNodeMath',x,y);n.operation=kind
  wire(g,a,n.inputs[0]);wire(g,v,n.inputs[1]);return n.outputs[0]
 def parameter(label,ind,x,y):
  n=add('ShaderNodeValue',x,y);n.label=label
  for row in meridian:key(n.outputs[0],'default_value',row[0],row[ind])
  return n.outputs[0]
 # Compute the same curve in sheet coordinates for the two text objects
 # and the machined stripes regardless of their local ink bounds.
 u=op('MULTIPLY',xyz.outputs[0],o.scale.x/318,-1720,230)
 u=op('ADD',o.location.x/318,u,-1535,230)
 q=parameter('Perspective',7,-1290,555)
 x=op('MULTIPLY',u,op('SUBTRACT',u,1,-1300,270),-1086,330)
 dx=op('MULTIPLY',x,q,-882,415)
 t=op('SUBTRACT',1,op('ADD',u,dx,-657,264),-459,242)
 dx=op('MULTIPLY',dx,318/o.scale.x,182,739)
 aa=parameter('Cubic',3,-641,-116)
 bb=parameter('Quadratic',4,-448,-420)
 cc=parameter('Slope',5,-17,-541)
 k=op('ADD',op('MULTIPLY',aa,t,-227,-57),bb,-22,-228)
 k=op('ADD',op('MULTIPLY',k,t,180,-46),cc,383,-237)
 k=op('MULTIPLY',k,t,569,18)
 dy=op('MULTIPLY',k,-1/o.scale.y,769,6)
 vector=add('ShaderNodeCombineXYZ',957,339)
 wire(g,dx,vector.inputs[0]);wire(g,dy,vector.inputs[1])
 setpos=add('GeometryNodeSetPosition',1319,414)
 wire(g,start.outputs[0],setpos.inputs[0]);wire(g,vector.outputs[0],setpos.inputs['Offset'])
 wire(g,setpos.outputs[0],end.inputs[0])
 o.modifiers.new('Perspective lettering','NODES').node_group=g
latitude(text('NORTHERN',0,0,186,31.7,'393738',1,title,'Normal'))
latitude(text('SAMI',203,0,115,32.6,'383738',1,title,'Bold'))
# The hatch is a single mesh with a bevel-free cut and a divided rail.
hpts=[];hfaces=[]
def band(x,y,w,h,skew,n=8):
 for i in range(n+1):
  u=i/n
  a=x+w*u
  hpts.extend([(max(0,min(318,a)),-y,0),(max(0,min(318,a-skew)),-(y+h),0)])
  j=len(hpts)-2
  if i:hfaces.append((j-2,j-1,j+1,j))
band(0,63.1,318,10.3,0,122)
for k in range(13):band(-4+26.57*k,37.2,15.06,27.2,23.5)
band(317,50,27,14,13)
latitude(mesh('Machine cut stripe',hpts,hfaces,paint('383739'),title))
ret=group('Survey target',330,-11,1,title)
for f,x,w,*rest in meridian:shift(ret,f,318+12*318/w,-11)
for x,y,w,h in [(0,0,24,2.5),(0,0,2.64,24)]:tile('Crosshair',x,y,w,h,drk,1,ret)
tile('Sight',0,0,6,6,'f7f3e7',2,ret)
visibility(title,(4785,4786),(4789,4800),(4810,hi))
grid=mounted('Legend',1636,336,2,front,1.13)
stripefill('Hatch',0,0,56,53,grid,2,'191d1a',10,.52)
stroke('Extent',[(15,0),(0,0),(0,55),(15,55)],drk,2.18,1,grid)
stroke('Extent',[(143,0),(158,0),(158,55),(143,55)],drk,2.18,1,grid)
growth(grid,4842,6)
for q0 in grid.children:
 if q0.name.startswith('Hatch'):
  q0.location.x=49
  growth(q0,4850,18)
for f,x,y in [(4842,1624,340),(4960,1636,336),(5125,1658,329),(5214,1673,327)]:shift(grid,f,x,y)
bars=mounted('Loading',1534,794,3,front,-4.152)
for j in range(2):
 border('Meter',0,26*j,223,13,glass('110d0c',.86),1.754,0,bars)
 v=plate('Estimate',0,26*j,223,13,glass('151716',.922),1,bars)
 for f,k in [(4837,.016),(4960,.164),(5023,.27),(5185,.493)]:size(v,f,k*(1-.225*j),1,1)
growth(bars,4842,13,'x')
for f,x,y in [(4842,1518,790),(4960,1526,794),(5125,1547,802),(5214,1562,808)]:shift(bars,f,x,y)
abstract(front,864,638,85,4841)
note=mounted('Amber glass',1231,308,2,back,1.94)
opalb(0,0,367,72,glass('ebb77d',.153),0,note)
text('INFORMATION',33,18,307,31,glass('ffffff',.122),1,note,'Bold')
growth(note,4785,7,'x')
hatching=mounted('Survey check',998,761,4,back,-3.71)
stripefill('Background',0,0,124,31,hatching,0,glass('716955',.26),6,.67)
growth(hatching,4785,6,'x')
for i in range(5):
 tile('Indicator',randomizer.randint(892,1817),randomizer.choice([218,289,573,847]),16,17,glass('e9a35e',.134),3,back)
