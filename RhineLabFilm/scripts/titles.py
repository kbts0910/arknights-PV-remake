# Screen geometry is drawn in source-pixel units, with Y down in the layouts.
C=collection('01    Paper & helices')
run('film/paper.py')
show(bed,(169,672))
def poly(name,p,paths,material,loc=(0,0,0),stroke=0):
 d=b.data.curves.new(name,'CURVE');d.dimensions='3D' if stroke else '2D';d.resolution_u=1
 if not stroke:d.fill_mode='BOTH'
 if stroke:
  d.bevel_depth=stroke/2;d.bevel_resolution=0;d.use_fill_caps=True
 for path in paths:
  if len(path)<3:continue
  spl=d.splines.new('POLY');spl.points.add(len(path)-1);spl.use_cyclic_u=not stroke
  spl.points.foreach_set('co',[v for x,y in path for v in (x,-y,0,1)])
 return obj(name,d,p,loc,material)
run('typography.py')
def first(a,z,fun):
 return lambda i:next((f for f in range(a,z+1) if fun(f)>i),z+1)
C=collection('02    Request & authentication')
access=coloranim('Permission',[(225,'030403'),(226,'b2b1ad')])
# Per-character onset in source frames. Spaces enter with the next word.
def schedule(*frames):
 return lambda i:frames[i]
letters('access',799,531,323,16,[(170,226)],access,at=schedule(
 170,172,172,173,174,175,176,176,176,177,177,178,178,179,179,180,180,182,182,182,183,183,184,185,186,187))
show(rect('Prompt',hud,936,539,6.5,2.6,black,2),(281,486))
letters('identity',951,531,322,16,[(281,364)],at=schedule(
 281,283,286,286,287,288,289,290,292,293,294,295,299,299,320,320,322,324,325,327,331,331,333,334,336,338))
letters('request',949,531,203,16,[(367,421)],at=schedule(
 367,369,371,372,373,374,375,377,377,378,379,380,381,382,384,386))
status=letters('processing',947,531,216,16,[(424,486)],at=schedule(
 424,426,427,428,429,431,431,432,433,434,434,435,436,437,439,440,445,450,455))
for f,n in [(469,16),(484,17)]:
 reveal(status,f,n)
C=collection('03    Infinity • draw and chase')
def mark(label,start,end,scale,m,animated):
 p=obj(label,None,hud)
 p.scale=(scale,scale,.001)
 # Three turns allow both trims to cross the contour seam.
 path=V['contour'][:-1]*3+[V['contour'][0]]
 line=poly('Trace',p,[[(x-155,y-70) for x,y in path]],m,stroke=26)
 show(line,(start,end))
 plus=obj('Positive',None,p)
 for w,h in [(50,15),(15,50)]:show(rect('Plus',plus,960,540,w,h,m),(247 if animated else start,end))
 minus=rect('Negative',p,960,540,46,15,m);show(minus,(247 if animated else start,end))
 letters('heavy',826,632,268,12,[(start,end)],m,'RHINE·LAB',p,0,first(232,255,lambda f:len(D[f]['logoLetters'])) if animated else None,22)
 for f in (range(start,end+1) if animated else range(663,673)):
  a=D[f]['logo'] if animated else D[355]['logo']
  key(line.data,'bevel_factor_start',f,(a['start']+1)/3)
  key(line.data,'bevel_factor_end',f,(a['start']+a['length']+1)/3)
  key(line.data,'bevel_depth',f,a['strokeWidth']/2)
  u=a['symbolScale']
  key(plus,'scale',f,(u,u,1));key(plus,'location',f,(a['plusX']-155,0,0))
  key(plus,'rotation_euler',f,(0,0,-radians(a['plusAngle'])))
  key(minus,'scale',f,(u*a['minusWidth']/46,u,1));key(minus,'location',f,(a['minusX']-155,0,0))
  if animated:key(p,'location',f,(a['offsetX']-293,9,1))
  else:
   q=shrink(f);key(p,'location',f,(0,-96*q,1));key(p,'scale',f,(scale*q,scale*q,.001))
mark('RHINE • LAB',229,486,.957,black,True)
C=collection('04    Fixed masthead')
for i,parts in enumerate([[('brand',61,121,266,35,'')],[('thin',60,166,267,14,'SYNTHESIZE INFORMATION')],[('thin',60,191,188,27,'ANALYSIS'),('heavy',272,191,54,27,'OS')]]):
 a=278+2*i
 ink=coloranim('Masthead %d'%i,[(a,'898784'),(a+1,'53514c'),(a+2,'222220'),(a+3,'020302')])
 p=obj('Slide %d'%i,None,hud)
 for k,x,y,w,h,txt in parts:letters(k,x,y,w,h,[(a,1024)],ink,txt,p,7)
 for f in range(a,a+24):key(p,'location',f,(D[f]['brand'][i]['x'],0,0))
power=obj('Powered by',None,hud)
for k,x,w,txt,n in [('thin',1583,126,'POWERED BY',0),('heavy',1716,104,'RHINE LAB',11)]:
 letters(k,x,954,w,13.5,[(279,1024)],black,txt,power,7,first(279,296,lambda f:D[f]['poweredLetters']-n),1)
for f in range(279,297):key(power,'location',f,(240*(1-D[f]['poweredLetters']/20),0,0))
show(rect('Terminal',hud,1848,959,25,6,black,7),(279,1024))
C=collection('05    Scan • variable arcs')
scan=obj('Orbit group',None,hud)
def pulse(color):
 return coloranim('Pulse '+color,[(f,'b5b2b1' if D[f]['ringScale']>1 and color=='040403' else 'efd2b9' if D[f]['ringScale']>1 and color=='f57908' else 'f3f2f1' if D[f]['ringScale']>1 else color) for f in range(524,531)])
ink=pulse('040403');glow=pulse('ffffff');amber=pulse('f57908')
arcs=[]
for i in range(6):
 o=poly(['Outside','Inside','Gate A','Gate B','Left','Right'][i],scan,[[(250*cos(j*pi/300),250*sin(j*pi/300)) for j in range(601)]],glow if i==1 else ink,stroke=2)
 arcs.append(o);show(o,(487,568))
dots=[]
for i in range(11):
 o=poly('Core' if i==4 else 'Orbital',scan,[[(cos(j*pi/36),sin(j*pi/36)) for j in range(72)]],amber if i<2 else glow if i==3 else ink)
 dots.append(o);show(o,(487,568))
for f in range(487,569):
 d=D[f];q=d['scan'];u=d['scanOrbit'];k=d['ringScale'];key(scan,'scale',f,(k,k,1))
 for i,o in enumerate(arcs):
  x=y=0
  if i<4:
   prefix=['outer','white','inner','inner'][i]
   radius=q['radius' if not i else prefix+'Radius'];start=q[prefix+'Start']+(pi if i==3 else 0);sw=q[prefix+'Sweep']
  else:
   side=u['sides'][i-4];x=side['x']-960;y=540-side['y'];radius=side['radius'];start=side['start'];sw=side['sweep'] if u['sideVisible'] else 0
  r0=max(.01,radius)/250
  key(o,'location',f,(x,y,0));key(o,'scale',f,(r0,r0,.001))
  key(o,'rotation_euler',f,(0,0,-start));key(o.data,'bevel_factor_end',f,max(0,min(sw/2/pi,1)))
  w=[max(2.85,.011*radius),max(4.4,.017*radius),2.5,2.5,2.18,2.18][i]
  key(o.data,'bevel_depth',f,w/(2*r0))
 for i,o in enumerate(dots):
  if i<4:
   ang=[q['orbit'],q['orbit']+pi,q['outerStart']+q['outerSweep'],q['whiteStart']][i]
   rr=[q['orbitRadius'],q['orbitRadius'],q['radius'],q['whiteRadius']][i]
   rad=[q['dotRadius'],q['dotRadius'],q['blackCap'],q['whiteCap']][i]
   x=cos(ang)*rr;y=-sin(ang)*rr
  elif i==4:x=y=0;rad=d['coreRadius'] if d['ornament'] else 0
  else:
   dot=u['satellites'][i-5];x=dot['x']-960;y=540-dot['y'];rad=dot['radius']
  key(o,'location',f,(x,y,1));key(o,'scale',f,(rad,rad,1))
# Measured relative to frame 521. Zoom and tracking continue shrinking
# after the orbit closes. The characters fade in at different rates.
reveal_spans=[(498,521),(491,493),(490,492),(489,490),(492,496),
 (493,499),(490,492),(494,506),(492,494),(493,497),(487,487),
 (493,503),(496,507),(495,512),(497,516),(494,502),(497,519),
 (493,496),(491,494),(498,510),(488,489)]
mats=[]
for i,(first_ink,solid) in enumerate(reveal_spans):
 points=[]
 for f in range(487,552):
  op=ramp(f,first_ink,solid) if first_ink<solid else 0
  if f>=545:op*=D[f]['permissionOpacity']
  points.append((f,[round(225*(1-op)+3)]*3))
 mats.append(coloranim('Permission %02d'%i,points))
line=letters('permission',777,530,366,20,[(487,550)],mats)
sx,sy,_=line.scale
ox,oy,oz=line.location
for f,(zoom,tracking) in enumerate(read('permission.json'),487):
 gap=tracking+.388912*zoom
 key(line.data,'space_character',f,1+2*gap/(sx*zoom))
 key(line,'scale',f,(sx*zoom,sy*zoom,1))
 key(line,'location',f,(ox*zoom,oy*zoom,oz))
C=collection('06    Welcome • knockout')
def shrink(f):return sample(f,[(663,1),(665,.91),(667,.812),(670,.67),(672,.49)])
welcome=obj('Welcome',None,hud)
exitcolors=[(664,'040403'),(667,'12202a'),(669,'227390'),(670,'499fb3'),(672,'a4dadd')]
head=coloranim('Welcome',[(569,'e6e8e6'),(570,'e6e4e1'),(571,'babcb8'),(572,'302e2d'),(573,'e9eae9'),(574,'e8e5e3'),(575,'a6a5a2'),(576,'030302')]+exitcolors)
wm=coloranim('Database',exitcolors)
panel=coloranim('Flash',[(569,'040403'),(571,'a4a4a2'),(573,'040403')])
show(rect('Start flash',welcome,960,540,470,392,panel,-2),(569,569),(571,571),(573,573))
letters('welcome',760,415,403,42,[(569,672)],head,p=welcome)
letters('database',760,542,402,28,[(626,627),(630,630),(632,633),(635,672)],wm,p=welcome)
bar=coloranim('Wipe',[(593,'030303'),(594,'676361'),(595,'676361'),(596,'030303')]+exitcolors)
span=[(588,589),(592,672)]
o=rect('Wipe',welcome,960,499,410,59,bar,-1);show(o,*span)
for f in range(588,612):
 h=D[f]['highlight'];key(o,'scale',f,(h,1,1));key(o,'location',f,(-205*(1-h),41,-1))
# Split glyphs precisely where the animated wipe intersects the type.
reverse,t,out=shader('Reverse • clipping boundary')
pos=sep(t,node(t,'TexCoord',-980,260).outputs['Window'],0,-730,260)
edge=value(t,'Wipe edge',-730,-80)
dark=node(t,'RGB',-420,-120).outputs[0]
light=node(t,'RGB',-420,-450).outputs[0]
for f in range(588,612):
 key(edge,'default_value',f,(755+410*D[f]['highlight'])/1920)
 key(dark,'default_value',f,col('817e7b' if f in (594,595) else '040403'))
 key(light,'default_value',f,col('858582' if f in (594,595) else 'e6edee'))
wire(t,mix(t,mathnode(t,'LESS_THAN',pos,edge,-350,270),dark,light),out)
letters('company',767,480,386,37,span,reverse,p=welcome)
mark('Seal',588,672,.662,wm,False)
for f in range(663,673):key(welcome,'scale',f,(shrink(f),shrink(f),1))
C=collection('07    File selection & classification')
signal=coloranim('Select',[(824,'272221'),(829,'594e48'),(833,'c6b9ae')])
for i,x in enumerate([85,445,947,1307]):
 for j,y in enumerate([477,571]):
  show(rect('Registration',hud,x,y,10,10,signal,4),(677+(i+j)%4,826))
line=rect('Rule',hud,1431,600,978,1.8,signal,5);show(line,(676,833))
for f in [676,680,685,693,700,709,718,820,825,827,830,833]:
 x=sample(f,[(676,1920),(680,1616),(685,1350),(693,1138),(700,1041),(709,974),(718,942),(820,942),(825,1002),(827,1104),(830,1350),(833,1920)])
 key(line,'location',f,(x/2,-60,5));key(line,'scale',f,((1920-x)/978,1,1))
letters('heavy',1008,515,237,21,[(674,763)],signal,'SELECTING FILES',at=schedule(674,676,678,679,681,683,684,686,688,691,691,693,694,696,698),spacing=.25)
for i in range(3):letters('bold',1248.6+i*7,531.9,3.4,3.4,[(703+5*i,725),(741+5*i,763)],signal,'.')
letters('heavy',973,515,304,21,[(765,833)],signal,'FILE NUMBER: X-001',at=schedule(765,765,766,767,768,768,769,769,770,771,771,772,773,773,774,775,775,776),spacing=1.55)
level=coloranim('Classification',[(937,'241d1e'),(940,'796f68'),(943,'ded4cf')])
letters('bold',1201,503,210,18,[(857,943)],level,'CONFIDENTIALITY:',at=schedule(857,858,859,859,860,861,861,862,863,863,864,865,865,866,867,867))
letters('heavy',1423,503,156,18,[(893,943)],level,'BUSINESS USE',at=schedule(893,894,895,896,897,897,898,899,901,901,902,903))
C=collection('08    Chinese captions')
for a,end,txt in read('captions.json'):
 o=typeset(txt,'Chinese',flat('Subtitle '+str(a),'ffffff'),shear=0 if a in (570,773,865) else .18,center=True)
 o.scale=(68.48,68.48,1)
 o.parent=hud
 o.location=(7.34,540-1044.875,9)
 show(o,(a,end))
