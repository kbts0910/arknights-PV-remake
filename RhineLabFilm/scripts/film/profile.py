"""Personnel search and department presentations. All positions are in source clock time."""
film_lens=6500
lens(d=film_lens);shutter(.34)
# Entry, hold, start of introduction, study, photo, data, release.
idx=['structure','energy','originium','ecology','expedition'].index(scene_name)
code=['STRU','NRG','ORIG','ECO','SCIEN'][idx]
def for_file(*values):return values[idx]
entry=for_file(2368,3037,3641,4191,4705)
slide=for_file(2412,3081,3669,4214,4729)
unveil=for_file(2423,3074,3673,4215,4741)
study=for_file(2464,3085,3673,4222,4774)
portrait=for_file(2725,3372,3816,4373,5280)
release=for_file(3014,3622,4173,4686,5250)
s['view_frame']=for_file(3000,3600,4144,4650,5087)
for fr,lbl in [(entry,'Fetch / '+code),(slide,'Index'),(study,'Section profile'),(portrait,'File'),(release,'Next file')]:
 if lo<=fr<=hi:tag(fr,lbl)
# The five index cards share three mechanical cams. The first and second
# enter one frame before their file cue. The last card has a shorter hold.
if idx<2:
 arrive=[(entry-2,2228),(entry-1,2083)]+[(entry+j,x) for j,x in enumerate(
            [1980,1895,1832,1775,1733,1695,1667,1643,1624,1609,1595,1585,1578,1571,1567,1564,1563])]
 turn=[1563,1457,1275,1098,967,871,797,739,693,656,626,602,583,569,559,553,548,546]
elif idx==2:
 arrive=[(entry-1,2277)]+[(entry+j,x) for j,x in enumerate(
            [2091,1941,1836,1756,1695,1654,1625,1604,1588,1578,1571,1568,1567])]
 turn=[1567,1530,1337,1101,941,832,754,695,650,617,591,574,562,555,552,551]
else:
 arrive=[(entry-1,2240)]+[(entry+j,x) for j,x in enumerate(
            [2007,1853,1752,1683,1637,1605,1584,1571,1565,1563])]
 turn=[1563,1454,1162,944,810,717,654,612,581,562,551,546]
 if idx==4:slide-=1
title_keys=arrive+[(slide+j,x) for j,x in enumerate(turn)]
xtarget=for_file(442,442,446,442,462)
leave=for_file([442,442,430,395,328,222,53,-205,-560],
               [442,430,395,328,222,53,-205,-560],
               [446,424,348,181,-80,-477],
               [442,422,358,230,11,-348],[])
if idx==4:
 title_keys.extend([(4752,545),(5176,xtarget),(5214,454)])
else:
 title_keys.extend([(title_keys[-1][0]+9,title_keys[-1][1]),(release-9,xtarget)])
 title_keys.extend([(release+j,x) for j,x in enumerate(leave)])
section('01    Archive light')
backdrop=tex('Archive / paper','surfaces/studio.png')
plate('Field',-5,-5,1930,1090,backdrop,-12)
run('film/spine.py')
section('02    Light table / acrylic carrier')
# The receding plate is a physical rectangle, 25% closer at its right edge.
# Printed layers are registered to the same plane with short Z spacers.
def workplane(name,depth):
 side=866;dz=film_lens*.25
 fix=screen_layer(name,depth)
 beam=group('Table • approach',960,540,0,fix)
 pivot=group('Left hinge',-155,-378,0,beam)
 pivot.rotation_euler[1]=-atan2(dz,side)
 pivot.scale.x=hypot(side,dz)/1200;pivot.scale.z=.026
 for f,k in [(unveil,.96),(study+35,.962),(portrait,.985),(min(release,hi),1.001)]:
  size(beam,f,k,k,1)
 if idx and idx<4:
  for i,x,ratio in [(0,960,1),(2,991,.991),(3,1035,.971),(4,1112,.931),(5,1220,.857),(6,1356,.754),(7,1511,.612),(8,1662,.459),(9,1774,.327),(10,1848,.214),(11,1892,.115),(12,1935,.02),(13,2047,.001)]:
   shift(beam,release+i,x,540);size(beam,release+i,ratio,ratio,ratio)
 elif idx==0:
  for i,x,k in [(0,960,1),(3,997,.994),(5,1072,.979),(6,1135,.969),(7,1234,.956),(8,1374,.926),(9,1539,.878),(10,1775,.83),(11,2169,.74)]:
   shift(beam,release+i,x,540);size(beam,release+i,k)
 return pivot
board=workplane('Projection glass',0)
# Faint honeycomb on the far wall remains when the dossier is retracted.
behind=screen_layer('Illuminated lattice',-4)
honey=tex('Acid-etched lattice','surfaces/lattice.png',False,.891)
plate('Etching',717,-101,1640,1309,honey,1,behind)
etch=tex('Etched surface','surfaces/silicate.png',False,.945)
tree=etch.node_tree
window=node(tree,'TexCoord',-1650,366).outputs['Window']
map_uv=node(tree,'VectorMath',-1320,351);map_uv.operation='MULTIPLY_ADD'
map_uv.inputs[1].default_value=(1920/1216,1.,1.)
map_uv.inputs[2].default_value=(-704/1216,0.,0.)
wire(tree,window,map_uv.inputs[0])
wire(tree,map_uv.outputs[0],next(n for n in tree.nodes if n.type=='TEX_IMAGE').inputs[0])
plate('Etching • glass',-28,-38,1312,832,etch,9,board)
shad=glass('988c6e',.27,'Cast shadow')
wht='fffefa';drk='060b0a'
def opalb(x,y,w,h,c,z,p=board,shadow=0):
 if shadow:plate('Recess',x+shadow,y+shadow*1.16,w,h,shad,z-1,p)
 return plate('Card',x,y,w,h,c,z,p)
def growth(o,when,frames=10,axes='xy',offset=0):
 orig=o.scale.copy()
 for dt,k in [(0,.0002),(.3,.335),(.65,.847),(1,1)]:
  v=list(orig)
  if 'x' in axes:v[0]*=k
  if 'y' in axes:v[1]*=k
  key(o,'scale',when+round(dt*frames),v)
 return o
def appear(o,a,z=None):
 show(o,(a,z or hi));return o
def slab(name,x,y,w,h,c,z,p,t0,d=9):
 g=group(name,x+w/2,y+h/2,z,p)
 growth(g,t0,d)
 tile(name,0,0,w,h,c,1,g)
 return g
def stripefill(name,x,y,w,h,p,z,c,spacing=14,weight=.55):
 pts=[];fs=[]
 for j in range(int((w+h)/spacing)+2):
  u=j*spacing;v=u+spacing*weight
  points=[(u,0),(v,0),(v-h,h),(u-h,h)]
  for edge,k in [(0,1),(w,-1)]:
   keep=[]
   for i,(a0,b0) in enumerate(points):
    a1,b1=points[(i+1)%len(points)]
    if (a0-edge)*k>=0:keep.append((a0,b0))
    if (a0-edge)*(a1-edge)<0:keep.append((edge,lerp(b0,b1,(edge-a0)/(a1-a0))))
   points=keep
  if len(points)>2:
   fs.append(list(reversed(range(len(pts),len(pts)+len(points)))))
   pts.extend((x0,-y0,0) for x0,y0 in points)
 return mesh(name,pts,fs,paint(c),p,(x,-y,z))
opalb(0,0,1200,756,tex('Optical bench • opal','surfaces/diffuser.png'),0)
opalb(58,-18,1157,761,glass('fffeff',.294),1)
opalb(322,-29,893,753,tex('Smoked substrate','surfaces/smoke.png',True,.973),2)
opalb(0,0,1200,756,glass('fbfafa',.044),3)
border('Exposed edge',0,0,1200,756,glass('a4a29a',.188),5.64,4,board)
stroke('Back edge',[(1198,-1),(1198,756),(932,756)],glass('86847c',.314),5.25,5,board)
border('Inside bevel',4,5,1192,749,glass('ffffff',.086),2.1,5,board)
border('Light',-3,-3,1201,757,glass('fffffd',.189),2.28,6,board)
for j in range(5):
 border('Diffuse contact',j*2.2,5+j*2,1200,756,glass('96866b',.008),7,1,board)
pinpoint=group('Fastener',130,50,6,board);pinpoint.scale.x=1.33
disc('Pin contact',0,0,15,glass('928674',.181),0,pinpoint)
disc('Bolt recess',0,0,9.2,'f5f5f3',1,pinpoint)
orbit('Bolt',-11,-9,12,'ffffff',4,2,pinpoint)
m,t,out=shader('Frosted glass • focus fade','ebe9e6')
vec=node(t,'TexCoord',-960,140).outputs['Window']
wire(t,image(t,'film/surfaces/studio.png',vec,-525,220).outputs[0],out)
lighting(m,t,variable(t,[(unveil-1,1),(unveil+5,.694 if idx==1 else .776),(unveil+10,.22 if idx==1 else .485),(unveil+16,.05 if idx==1 else .125),(unveil+22,0)],'Opaque'))
appear(plate('Focus',-35,-40,1310,842,m,15,board),lo,unveil+22)
if idx<4:run('film/person.py')
run('film/studies.py')
for f,k in [(entry,.575),(slide,.58),(slide+6,.564),(slide+18,.51),(study+25,.37),(release,.48),(release+4,.604),(release+8,.79)]:key(r,'motion_blur_shutter',f,k)
