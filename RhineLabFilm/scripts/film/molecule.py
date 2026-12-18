"""A five-membered glass ring and a single side group, rotating as one rigid body."""
sample_plate=group('Bond diagram',1135,382,0,back)
wash=glass('eaaa40',.484)
stripefill('Amber hatch',0,0,137,137,sample_plate,4,wash,20,.453).location=(-68,68,4)
growth(sample_plate,2494,8)
# Technical monochromes in a softer focal plane.
caption=group('Ground inscription',1211,408,7,back)
opalb(0,0,430,103,glass('ffffff',.34),1,caption,13)
opalb(0,3,347,92,glass('91919e',.19),3,caption)
text('STRUCTURAL',20,32,312,34,glass('ffffff',.38),4,caption,'Bold')
stroke('Sample axis',[(359,81),(410,18)],'adada9',6,5,caption)
opalb(351,5,75,94,glass('ffffff',.95),4,caption)
opalb(375,15,29,10,'e1e1e3',6,caption)
growth(caption,2497,8)
chart=group('Background diagram',986,698,10,back)
faint=glass('4a494b',.22)
for dx,dy in [(0,-51),(58,6),(-55,-4)]:
 pts=[(dx+43*cos(i*pi/3),dy+43*sin(i*pi/3)) for i in range(6)]
 stroke('Ring',pts,faint,7,1,chart,True)
 for j in range(0,6,2):disc('Atom',pts[j][0],pts[j][1],10,faint,1.1,chart)
growth(chart,2491,9)
bginfo=mounted('Info',1012,724,5,back,-3.4)
text('INFO',0,0,203,72,glass('ffffff',.58),2,bginfo,'Bold')
opalb(-4,28,261,16,glass('c3bdb8',.688),3,bginfo)
growth(bginfo,2503,12)
visibility(sample_plate,(2491,cutaway+10))
# The central six positions were fitted at five instants. This one axis is the
# best rigid solution to the projected screen centres, in Blender's Y-up space.
cx,cy=1368.76,549.51
positions=[(1260,340,62.5,43.3),(1572.5,415,25.77,65.4),(1600,710,-72.88,49.52),(1282.5,782.5,-91.82,44.41),(1097.5,550,-20.56,39.32),(1490,532.5,213.06,57.2)]
vecs=[Vector(((x-cx)*(1-z/film_lens),-(y-cy)*(1-z/film_lens),z)) for x,y,z,rad in positions]
def vitrine(name,stock):
 mat=cap_shader(name,stock)
 t=mat.node_tree
 emission=t.nodes['Emission']
 reflected=emission.inputs[0].links[0].from_socket
 # The glass is overexposed just at the advancing lower edge.
 y=sep(t,node(t,'TexCoord',-1750,-575).outputs['Window'],1,-1502,-545)
 threshold=variable(t,[(f,1.-j/1080) for f,j in [(2484,70),(2488,221),(2490,293),(2494,337),(2498,411),
                     (2503,522),(2505,620),(2510,793),(2512,855),(2516,893),(2521,1090)]],'Scanner',-1498,-895)
 difference=mathnode(t,'SUBTRACT',y,threshold,-1246,-499)
 gain=mathnode(t,'MULTIPLY',difference,95,-941,-486,True)
 edge=mathnode(t,'MULTIPLY',difference,6.41,-639,-198,True)
 chrome=node(t,'VectorMath',-617,429);chrome.operation='SCALE'
 wire(t,reflected,chrome.inputs[0]);chrome.inputs[3].default_value=1.486
 wire(t,mix(t,edge,chrome.outputs[0],reflected,-172,182),emission.inputs[0])
 lighting(mat,t,mathnode(t,'MULTIPLY',gain,.917,-462,-298))
 return mat
glassy=vitrine('Polished quartz','quartz')
frost=vitrine('Quartz tube','tapered')
def network(shadow=False):
 g=group('Chemical shadow' if shadow else 'Molecular sample',cx+26*shadow,cy+31*shadow,-206*shadow,bench)
 g.rotation_mode='QUATERNION'
 rate=Vector((-.093302,-.200501,.242237))
 for f in [2480,2510,2550,2600,2650,2690,2724]:
  key(g,'rotation_quaternion',f,Quaternion(rate.normalized(),rate.length*(f-2600)/100))
 for i,v in enumerate(vecs):
  q=sphere('Atom %02i / '%i+('shadow' if shadow else 'clear'),v,positions[i][3],shad if shadow else glassy,g,32 if shadow else 72,22 if shadow else 54)
  if not shadow and i in [0,1,2]:
   d=positions[i][3];offset=[(-.64,.53,.525),(.397,.502,.78),(.365,-.42,.831)][i]
   bubble=sphere('Internal bubble',Vector(offset)*d,d*.23,glassy,q,30,20);bubble.scale.z=.664
 for i,j in [(0,1),(1,2),(2,3),(3,4),(4,0),(1,5)]:
  a=vecs[i];vec=vecs[j]-a
  radius1=positions[i][3];radius2=positions[j][3]
  start=radius1*.885;end=vec.length-radius2*.866
  d=end-start
  profile=[(radius1*.392,start),(radius1*.342,start+d*.067),(11.72,start+d*.218),(9.42,start+d*.396),(9.49,start+d*.557),(10.96,start+d*.784),(radius2*.311,start+d*.936),(radius2*.361,end)]
  if i==1 and j==5:
   profile=[(16.4,start),(12,start+d*.16),(11,start+d*.375),(12.7,start+d*.799),(15.23,end)]
  shaft=spin_mesh('Bond %d to %d'%(i,j),profile,shad if shadow else frost,g,a,n=28 if shadow else 48,loop=False)
  shaft.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
  if not shadow:
   for rate0,rad in [(.064,radius1*.341),(.918,radius2*.321)]:
    t0=start+d*rate0
    collar=spin_mesh('Joint',[(rad*.91,t0-2.46),(rad*1.13,t0-1.44),(rad*1.18,t0+.391),(rad,t0+2.41)],glassy,shaft,n=42)
   if j==5:
    for v0 in [.206,.287,.718,.763,.823]:
     t0=start+d*v0
     spin_mesh('Seal',[(11.7,t0-1.7),(14.52,t0-.88),(14.52,t0+.93),(11.8,t0+1.75)],glassy,shaft,n=44)
 if shadow:visibility(g,(2514,cutaway+10))
 return g
shad=glass('a5997d',.126)
# Shadow sits on the glass instead of intersecting the transparent balls.
shadowmodel=network(True);shadowmodel.location.z=-595
shadowmodel.location.x+=38.2;shadowmodel.scale=(1.084,1.084,.9)
molecule=network()
visibility(molecule,(2482,cutaway+11))
abstract(front,1668,624,116,2521)
indicator=mounted('Molecular assay',1176,842,2,front,-4.32)
border('Track',0,0,411,15,glass('ffffff',.81),2,0,indicator)
progress=plate('Remaining',411,1,406,13,glass('ffffff',.661),1,indicator)
for f,v in [(2520,-1),(2572,-.997),(2600,-.946),(2650,-.841),(2700,-.643),(2711,-.594)]:size(progress,f,v,1,1)
growth(indicator,2514,16,'x')
run('film/research_label.py')
