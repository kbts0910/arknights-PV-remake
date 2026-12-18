"""The closed optical assembly, mounted on the lifting X-001 carriage.
This runs only for the feature. The original pilot and its 01–12 hierarchy
remain independently buildable. The continuation scene supplies the same
live lettering, turned profiles, fasteners and spline geometry.
"""
run('film/vellum.py')
run('film/refractor.py')
def install():
 global C
 enter=756
 for obj0 in [shell,*target.objects]:show(obj0,(enter,1024))
 # The narrow guide is translucent near its base, with two cooler
 # folds and a pale seam that runs to the foot of the sleeve.
 lamp,t,out=shader('Moulded jacket • side light','ecdfd8')
 x,y,z=unpack(t,node(t,'TexCoord',-1432,250).outputs['Generated'],-1245,249)
 glow=animate(t,'Grazing light',[(756,.25),(774,.48),(786,.49),(821,.583),(831,.345),(842,0)],-754,714)
 lens=mathnode(t,'SUBTRACT',1,mathnode(t,'POWER',z,4,-837,262),-657,284)
 shade=mathnode(t,'MULTIPLY',glow,lens,-439,493)
 lay=mathnode(t,'SINE',mathnode(t,'MULTIPLY',y,12,-872,-205),0,-669,-175)
 lay=mathnode(t,'ADD',mathnode(t,'MULTIPLY',lay,.17,-463,-194),.324,-241,-231)
 c=mix(t,lay,col('f3ece6'),col('e1d4c9'),-153,29)
 c=mix(t,shade,c,col('ffdc9e'),160,192)
 wire(t,c,out)
 shell.data.materials[2]=lamp
 for m in target.objects:
  if not m.name.startswith('Index'):m.data.materials[0]=lamp
 # Preserve all scan marks and moving diagonal traces from the first shot.
 for o in list(hero.children):
  if not (o.name.startswith(('Rotor','Spool','Torx','Printed identification')) or o.type=='FONT'):continue
  b.data.objects.remove(o,do_unlink=True)
 shell.data.materials[0]=flat('Frost • solid backing','efe8e3')
 with b.data.libraries.load(str(root/'cache/segments/reels.blend'),link=False) as (src,dst):
  dst.collections=[n for n in src.collections if n[:2] in ('01','03','04','05','06','07','08')]
  dst.objects=['Carrier / die line']
 for c in dst.collections:
  c.name='13   '+c.name
  s.collection.children.link(c)
 C=collection('13    Closed / optical guides')
 die=dst.objects[0]
 C.objects.link(die)
 members=[die]+[o for c in dst.collections for o in list(c.objects)]
 def part(name):return next(o for o in members if o.name.startswith(name))
 cover=part('X-001 / cover')
 pivot=part('Table / tilt')
 wheel=part('Table / azimuth')
 # The period before the cut already contains the entire stack.
 rack=part('Stack under X-001')
 for o in list(rack.children_recursive)[::-1]+[rack]:
  members.remove(o);b.data.objects.remove(o,do_unlink=True)
 caseparts=set(cover.children_recursive)
 for o in members:
  if o.type!='EMPTY':
   o.animation_data_clear();show(o,(enter if o in caseparts else 970,1024))
  else:o.empty_display_size=.1
 # Remove sub-frame extrapolation of the departing jacket. Raised details
 # remain just below the optical sheet when the case is upright.
 for o in [pivot,wheel,cover]:o.animation_data_clear()
 cover.parent=hero;cover.rotation_euler=(pi/2,0,0)
 # Top-centre position, width and height to the lower shoulder. The
 # camera projection supplies the rest of the keystone during the turn.
 cases=[(771,0,3.698,5.011,3.654),(962,0,3.698,5.011,3.654),(969,0,3.698,5.011,3.654),(976,-.004,3.689,5.036,3.616),(984,-.001,3.688,5.032,3.648),
        (990,.001,3.69,5.031,3.647),(1000,.0023,3.692,5.0284,3.6484),
        (1010,.0026,3.694,5.0264,3.6515),(1020,.001,3.692,5.0297,3.6364),(1024,0,3.6897,5.0332,3.6321)]
 for f,x,z,w,h in cases:
  key(cover,'location',f,(x,-.018,z));key(cover,'scale',f,(w/1584,h/1050,.00116))
 # Optical depth in the stowed position is compressed by the cover.
 # Shear the depth axis towards the oblique eye. Preserve the radii and
 # all occlusions of the actual spools instead of projecting an image.
 pivot.parent=hero;pivot.rotation_euler=(0,0,0)
 sl=.000181/.00039
 pivot.matrix_parent_inverse=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,sl,0),(0,0,0,1)))
 wheel.location=(0,0,0);wheel.scale=(1,1,1)
 rig=[(969,-.467,1.993,-.22,2.484,2.619),(976,-.452,1.98,-.036,2.497,2.64),
      (978,-.445,1.976,.013,2.4973,2.658),(980,-.438,1.966,.0376,2.49791,2.69725),
      (982,-.434,1.9647,.1067,2.5004,2.7121),(986,-.4294,1.9612,.2595,2.503,2.73946),
      (992,-.42267,1.95878,.36504,2.50105,2.75302),(998,-.41766,1.95689,.40128,2.50042,2.75869),
      (1004,-.41619,1.95449,.40543,2.50116,2.76206),(1010,-.41536,1.9542,.40894,2.50052,2.76237),
      (1020,-.4169,1.951,.37375,2.50212,2.76246),(1024,-.41811,1.94863,.3727,2.50379,2.76292)]
 for f,x,z,phi,kx,ky in rig:
  key(pivot,'location',f,(x,z-sl*.067,.067));key(pivot,'scale',f,(kx*.001,ky*.001,.00039))
  key(wheel,'rotation_euler',f,(0,0,-radians(phi)))
 s.cycles.transparent_max_bounces=54;s.cycles.min_transparent_bounces=32
 # Frost is a single transmitting sheet, in front of both spools. It is
 # held at the same angular size as the cover while the eye moves.
 polarise(part,members)
 make_frost(enter,cases)
 louvres(cases)
 run('film/registration.py')
def carriage_eye(f):
 yaw,e,sc,x,y,dist=poses[str(f)]
 R=Matrix.Rotation(-radians(yaw),3,'Z')@Matrix.Rotation(radians(90-e),3,'X')
 v=Vector((0,0,1.85))+R@Vector(((960-x)/sc,(y-540)/sc,dist))
 x0,z0,sx,sz,ry=carriages[f][6:11]
 return Matrix.Diagonal((1/sx,1.,1/sz))@(Matrix.Rotation(-ry,3,'Y')@(v-Vector((x0,0,z0))))
def make_frost(enter,cases):
 m,t,out=shader('Vellum • withdrawal','ece6e2')
 xyz=node(t,'TexCoord',-2860,240).outputs['Generated']
 x,y,z=unpack(t,xyz,-2610,235)
 film=frosted_windows(t,x,z)
 wire(t,film,out)
 # Solve for transmission of the lit area, independent of wipe position.
 focus=animate(t,'Dissolving emulsion',[(969,.0),(971,.06),(973,.215),(976,.418),(978,.494),(980,.591),(982,.663),
  (984,.751),(986,.833),(988,.905),(990,.957),(994,.993),(999,1)],-1650,-935)
 edge=animate(t,'Clear line',[(970,.968),(972,.787),(974,.663),(976,.58),(978,.518),(980,.461),
  (982,.326),(984,.236),(986,.17),(988,.104),(990,.037),(993,-.14)],-2180,-526)
 advance=mathnode(t,'SUBTRACT',z,edge,-1892,-560)
 advance=mathnode(t,'MULTIPLY',advance,4.61,-1642,-516)
 advance=mathnode(t,'ADD',advance,.5,-1436,-501,True)
 sharp=mathnode(t,'MULTIPLY',advance,focus,-1193,-691)
 alpha=mathnode(t,'SUBTRACT',.986,sharp,-970,-506,True)
 vent=mathnode(t,'MULTIPLY',mathnode(t,'GREATER_THAN',x,.649,-1870,-275),mathnode(t,'LESS_THAN',z,.168,-1870,-70),-1678,-168)
 alpha=mathnode(t,'MULTIPLY',alpha,mathnode(t,'SUBTRACT',1,mathnode(t,'MULTIPLY',vent,.088,-1400,-137),-1208,-228),-654,-440)
 # The reflected embossing remains legible in the beam at the foot of
 # X-001. The key moves away before the corner indicators appear.
 side=mathnode(t,'LESS_THAN',x, .098,-1618,-2930)
 kick=animate(t,'Emboss / backlight',[(756,.182),(771,.601),(792,.69),(824,.626),(832,.074),(841,.026),(953,.024),(982,0)],-1578,-3162)
 gain=mathnode(t,'MULTIPLY',side,kick,-1305,-2889)
 gain=mathnode(t,'MULTIPLY',gain,mathnode(t,'LESS_THAN',z,.665,-1659,-3494),-940,-2976)
 alpha=mathnode(t,'SUBTRACT',alpha,gain,-698,-2837,True)
 # Small windows leave the paper label, index tab and two bolts uncovered.
 def inside(q,lo,hi,x0,y0):
  l=mathnode(t,'GREATER_THAN',q,lo,x0,y0)
  r=mathnode(t,'LESS_THAN',q,hi,x0,y0-205)
  return mathnode(t,'MULTIPLY',l,r,x0+226,y0-80)
 for i,(l,r,d,h) in enumerate([(.108,.287,.782,.907),(.031,.094,.935,1.02)]):
  x0=-2170;y0=-1200-i*358
  ix=inside(x,l,r,x0,y0);iz=inside(z,d,h,x0+521,y0)
  mask=mathnode(t,'MULTIPLY',ix,iz,-1156,y0-46)
  alpha=mathnode(t,'SUBTRACT',alpha,mask,-826+i*217,y0,True)
 for i,(cx,cy) in enumerate([(.9726,.951),(.026,.044)]):
  # The circular cutouts clear only the cap, keeping the resin outside
  # the recess translucent until the wipe has passed.
  u=mathnode(t,'SUBTRACT',x,cx,-2175,974+i*490)
  h=mathnode(t,'SUBTRACT',z,cy,-2175,711+i*490)
  h=mathnode(t,'MULTIPLY',h,.668,-1974,711+i*490)
  m0=mathnode(t,'MULTIPLY',u,u,-1730,974+i*490)
  m1=mathnode(t,'MULTIPLY',h,h,-1730,711+i*490)
  rad=mathnode(t,'ADD',m0,m1,-1505,839+i*490)
  hole=mathnode(t,'LESS_THAN',rad,.000145,-1293,836+i*490)
  op=animate(t,'Cap visibility',[(771,.847),(958,.847),(969,.842),(980,.73),(987,.52)],-971,822+i*490)
  alpha=mathnode(t,'MULTIPLY',alpha,mathnode(t,'SUBTRACT',1,mathnode(t,'MULTIPLY',hole,op,-732,885+i*490),-494,877+i*490),-245+i*215,867+i*490)
 e=t.nodes.get('Emission');emitter=t.nodes.get('Material Output')
 wire(t,alpha,e.inputs[1])
 trans=node(t,'BsdfTransparent',655,-264)
 wire(t,mathnode(t,'SUBTRACT',1,alpha,398,-551),trans.inputs[0])
 add=node(t,'AddShader',943,50);emitter.location=(1162,50)
 wire(t,e.outputs[0],add.inputs[0]);wire(t,trans.outputs[0],add.inputs[1]);wire(t,add.outputs[0],emitter.inputs[0])
 veil=mesh('Frost • transmission front',[(-.5,0,0),(.5,0,0),(.5,0,1),(-.5,0,1)],[(0,1,2,3)],m,hero)
 show(veil,(enter,998))
 for f in range(enter,1000):
  eye=carriage_eye(f)
  depth=sample(f,[(771,-.052),(960,-.052),(965,-.067),(969,-.293)])
  k=(depth-eye.y)/(-.018-eye.y)
  mid,top,w,h=[sample(f,[(q[0],q[j]) for q in cases]) for j in range(1,5)]
  hh=h*(1062/1050)
  anchor=eye+(Vector((mid,-.018,top-hh))-eye)*k
  key(veil,'location',f,anchor);key(veil,'scale',f,(w*k,1,(hh+.043)*k))
install()
run('film/lattice.py')
