# A right-handed stage. -Y faces the visitor, Z is the only axis of travel.
C=collection('09    Library • linked cases')
poses=read('camera.json')
feature='--segment' in sys.argv
if feature:
 carriages={int(f):v for f,v in read('film/carriages.json').items()}
 for f,v in carriages.items():poses[str(f)]=v[:6]
# Exposure is a fraction of one 25 fps frame. Cycles integrates camera and
# object transforms over the same interval. Keep both cuts almost instantaneous.
r.use_motion_blur=True
r.motion_blur_position='CENTER'
for f,shutter in [(169,.001),(672,.001),(673,.001),(675,.32),(680,.24),
    (686,.26),(694,.35),(700,.49),(705,.29),(710,.16),(719,.23),(728,.28),
    (735,.31),(740,.38),(745,.33),(753,.21),(767,.24),(770,.025),(771,.025),
    (776,.28),(792,.22),(812,.23),(821,.31),(832,.38),(838,.34),(848,.17),
    (854,.09),(943,.09),(950,.18),(963,.29),(972,.26),(980,.18),(990,.15),(1024,.16)]:
 key(r,'motion_blur_shutter',f,shutter)
def field(row,lane,f):
 def bell(x,w):return exp(-.5*(x/w)**2)
 # Each tray catches the crest in succession. The rebound is a broad
 # travelling slope, then it folds into the central V around X-001.
 phase=row-2.6*lane-(f-694.8)*1.68
 outgoing=(2.52*bell(phase,5.9)-.17*bell(phase-7,3.6))*smooth(f,685,695)*(1-smooth(f,702,710))
 phase=row+.9*lane-(747.6-f)*1.55
 returning=(3.19*bell(phase,8.7)-.20*bell(phase-12,4.2))*smooth(f,726,737)*(1-smooth(f,739,748))
 dist=abs(row)
 age=f-739-dist*.81
 amp=2.13-.157*(sqrt(row*row+.68)-.825)
 phase2=max(0,age-9)/25
 hold=max(-.23,amp)*(1-.735*smooth(f,763,784)*(1-bell(lane,.48)))
 hold*=smooth(age,0,14)*(1+.09*sin(phase2*6)*exp(-phase2*1.93))
 rear=max(0,lane)*smooth(f,814,845)*(1-smooth(f,940,966))
 return outgoing+returning+hold+.17*rear+.15*lane*smooth(f,676,681)*(1-smooth(f,752,761))
def lift(f):
 return sample(f,[(765,0),(772,.08),(778,.28),(785,.53),(792,.59),(811,.59),(816,.64),(820,.86),(823,1.21),(825,1.58),(827,1.91),(829,2.16),(831,2.44),(834,2.99),(837,3.49),(841,3.68),(848,3.74),(951,3.74),(987,3.61)])
def arrange(f):
 return field(0,0,f)+lift(f)
if feature:run('film/tide.py')
def uvpair(t,x,y,loc=(-1250,0)):
 n=node(t,'CombineXYZ',*loc)
 wire(t,x,n.inputs[0]);wire(t,y,n.inputs[1]);return n.outputs[0]
def unpack(t,v,x=-1400,y=0):
 n=node(t,'SeparateXYZ',x,y);wire(t,v,n.inputs[0]);return n.outputs
def animate(t,name,pts,x,y):
 out=value(t,name,x,y)
 for f,v in pts:key(out,'default_value',f,v)
 return out
def library(kind,axes):
 m,t,out=shader('Polymer • '+kind,'dcc7b8')
 uv=unpack(t,node(t,'TexCoord',-1740,300).outputs['Generated'],-1500,300)
 v=uvpair(t,uv[axes[0]],uv[axes[1]],(-1300,320))
 light=animate(t,'Oblique lighting',[(718,0),(753,1),(935,1),(986,.68)],-990,590)
 c=mix(t,light,*[image(t,kind+str(i)+'.png',v,-1070,370-i*300).outputs[0] for i in range(2)],-680,360)
 # Object color controls the warm band that crosses the selected row.
 o=node(t,'ObjectInfo',-720,40);fc=sep(t,o.outputs['Color'],0,-500,40)
 c=mix(t,fc,c,col('ffdfa3' if kind!='top' else 'fff4cf'),-300,330)
 # The thin bevel and broad face catch separate reflections from the key.
 geo=node(t,'NewGeometry',-1100,960)
 norm=sep(t,geo.outputs['Normal'],2,-850,960)
 bevel=mathnode(t,'MULTIPLY',norm,norm,-620,920)
 bevel=mathnode(t,'MULTIPLY',bevel,mathnode(t,'SUBTRACT',1,bevel,-440,1020),-230,940)
 bevel=mathnode(t,'MULTIPLY',bevel,.58,-20,940,True)
 c=mix(t,bevel,c,col('fff8eb'),165,620)
 v=node(t,'TexCoord',-1700,-510).outputs['Window']
 masks=[image(t,'pool%d.png'%i,v,-1440,-460-305*i).outputs[0] for i in range(4)]
 mask=masks[0]
 for i,pts in enumerate([[(718,0),(748,1)],[(818,0),(842,1)],[(952,0),(991,1)]]):
  fac=animate(t,'Lighting cue '+str(i),pts,-1050+260*i,-360-i*280)
  mask=mix(t,fac,mask,masks[i+1],-960+250*i,-520-i*280)
 gain=animate(t,'Intensity',[(673,0),(676,.60),(683,1.04),(693,1.15),(700,1.19),(709,.87),(725,.90),(740,1.11),(747,1.27),(777,1.27),(824,1.30),(840,.95),(933,.93),(955,.75),(986,.95)],-210,-320)
 a=mathnode(t,'MULTIPLY',mask,gain,-3,-240,True)
 # A low level of diffuse fill preserves the silhouettes at the frame edges.
 a=mathnode(t,'ADD',a,.042,157,-240,True)
 gainLane=sep(t,o.outputs['Color'],1,-190,-715)
 a=mathnode(t,'MULTIPLY',a,gainLane,225,-490,True)
 wire(t,mix(t,a,col('eae5e2'),c),out)
 return m
face=library('face',(0,2));top=library('top',(0,1));edge=library('edge',(1,2))
def boxdata(name,dx,dy,dz,mats):
 v=[(x,y,z) for z in (0,dz) for y in (0,dy) for x in (-dx/2,dx/2)]
 me=b.data.meshes.new(name);me.from_pydata(v,[],[(0,1,5,4),(2,6,7,3),(4,5,7,6),(0,2,3,1),(0,4,6,2),(1,3,7,5)])
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):p.material_index=i//2
 me.update();return me
case=boxdata('Stack • 5.00 × 0.285 × 3.70',5,.301,3.7,[face,top,edge])
def card(row,lane):
 o=obj('Lane %+d   /   %+.2d'%(lane,row),case,None,(5.2*lane,-.561*row,0))
 show(o,(673,1024 if lane or row else 770))
 bevel=o.modifiers.new('Light catch','BEVEL');bevel.width=.017;bevel.segments=3
 # Slide separate trays into alignment before selection.
 for frame,w in [(673,5.97),(719,5.97),(730,5.74),(750,5.28),(759,5.2)]:
  o.location.x=w*lane;o.keyframe_insert(data_path='location',index=0,frame=frame)
 for f in [*range(674,847),946,*range(948,982,2)]:
  o.location.z=field(row,lane,f);o.keyframe_insert(data_path='location',index=2,frame=f)
 strength=exp(-.5*(row/.43)**2)
 for f,k in [(680,0),(696,0),(715,0),(722,.87),(734,.83),(744,.56),(757,.56),(770,.58),(786,.78),(815,.78),(831,.91),(945,.91),(958,.56),(981,0)]:
  late=smooth(f,955,981)
  focus=lerp(1,exp(-.21*max(0,lane)**2),smooth(f,730,771))
  fade=lerp(focus,1 if lane==0 else .055,late)
  if f<=744:fade*=(1-.76*smooth(row,14,20))*(.78+.22*smooth(row,0,10))
  if f>=958:fade*=1-.94*smooth(-row,0,8)*late
  if lane!=0 and f>=831:fade*=.87
  if lane==0:fade*=1-.72*smooth(f,813,839)*smooth(-row,0,6)
  if lane>0:fade*=1-.60*smooth(f,810,844)*(1-smooth(row,1,7))
  if lane<0:fade*=1-.65*smooth(f,807,839)
  if f<=722:fade*=1-.34*smooth(lane,0,1)
  fade*=.978+.022*sin(3.27*row+2*lane)
  key(o,'color',f,(k*strength,fade,0,1))
 return o
for lane in range(-2,3):
 for row in range(-15,21):
  if lane or row:card(row,lane)
hero_proxy=card(0,0)
C=collection('10    X-001 • captive carriage')
hero=obj('X-001   /   Z lift')
hero.empty_display_type='CUBE';hero.empty_display_size=.23
# Focus travels with the filmed plane. Aperture is scaled for the metre-sized
# library props; the near/far stacks go soft before the registration marks do.
dof=cam.data.dof;dof.use_dof=True;dof.aperture_blades=9
for f,aperture in [(169,128),(672,128),(673,.22),(683,.29),(694,.20),
 (701,.16),(712,.36),(724,.33),(739,.22),(748,.23),(764,.19),(790,.22),
 (819,.24),(836,.40),(846,.72),(947,.72),(969,.58),(985,.84),(1024,.92)]:
 key(dof,'aperture_fstop',f,aperture)
key(dof,'focus_distance',672,4)
# Camera is solved around the front surface centre. The lens is keyed in mm.
for f in range(673,1025):
 yaw,e,sc,x,y,dist=poses[str(f)]
 height=arrange(f)
 key(dof,'focus_distance',f,dist+sample(f,[(673,0),(696,-2),(720,-1.5),(739,-2.2),(760,-1.65),(827,-1.3),(843,0)]))
 if feature and f in carriages:
  x0,z0,sx,sz,ry=carriages[f][6:11]
  key(hero,'location',f,(x0,0,height+z0))
  key(hero,'scale',f,(sx,1,sz))
  key(hero,'rotation_euler',f,(0,ry,0))
 else:key(hero,'location',f,(0,0,height))
 ref=height*smooth(f,732,743)
 rot=Matrix.Rotation(-radians(yaw),3,'Z') @ Matrix.Rotation(radians(90-e),3,'X')
 aim=Vector((0,0,ref+1.85))
 eye=aim+rot@Vector(((960-x)/sc,(y-540)/sc,dist))
 key(cam,'location',f,eye);key(cam,'rotation_euler',f,(radians(90-e),0,-radians(yaw)))
 focal(f,sc*dist*36/1920)
# Exposed index carriage and the small pools of transmitted light below the case.
C=collection('09b    Illuminated carrier')
amber=coloranim('Carrier ? transmitted light',[(823,'ffc67f'),(842,'e0cfc1'),(952,'e0cfc1'),(985,'e8d8c9')])
rim=flat('Rim','f8ebd9')
shoe=obj('Illuminated docking edge',boxdata('Guide rail',4.94,.254,.33,[amber,rim,amber]),None,(0,.018,5.495))
show(shoe,(838,1024))
for f in (838,840,844,950,960,975,990):
 key(shoe,'scale',f,(1,1,smooth(f,837,845)*(1-.67*smooth(f,949,990))))
# Local optical material. All rings sample the same soft layer before the wipe.
def localuv(t):
 a=unpack(t,node(t,'TexCoord',-2100,0).outputs['Generated'],-1870,0)
 return uvpair(t,a[0],a[2],(-1660,0))
def plate(name,tex,rim=False):
 m,t,out=shader(name,'ebe6e2')
 v=localuv(t)
 sharp=image(t,tex+'.png',v,-1150,390).outputs[0]
 if not rim:
  wire(t,sharp,out);return m
 coord=node(t,'TexCoord',-2150,-470);coord.object=hero
 a=unpack(t,coord.outputs['Object'],-1900,-500)
 u=mathnode(t,'ADD',mathnode(t,'MULTIPLY',a[0],.2,-1710,-400),.5,-1510,-400)
 h=mathnode(t,'DIVIDE',a[2],3.7,-1710,-700)
 soft=image(t,'vellum.png',uvpair(t,u,h,(-1300,-400)),-1020,-380).outputs[0]
 front=animate(t,'Frost line',[(f,sample(f,[(970,1.21),(974,1.08),(976,.93),(980,.39),(983,.15),(988,-.21)])) for f in range(970,991)],-940,-770)
 mask=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',h,front,-600,-630),5.8,-390,-630)
 mask=mathnode(t,'ADD',mask,.5,-180,-630,True)
 if tex.startswith('ring'):
  # Light and dark lips along the true turned edge.
  n=node(t,'NewGeometry',-770,500);z=sep(t,n.outputs['Normal'],2,-570,500)
  z=mathnode(t,'MULTIPLY',z,.052,-370,500)
  br=node(t,'BrightContrast',-140,450);wire(t,sharp,br.inputs[0]);wire(t,z,br.inputs[1]);sharp=br.outputs[0]
 if tex.startswith('ring'):
  # A softbox seen in the turned metal sweeps across the two rims
  # as the camera faces the archive. Keep the brightest return off the paper.
  vec=node(t,'VectorMath',-740,870);vec.operation='REFLECT'
  wire(t,n.outputs['Incoming'],vec.inputs[0]);wire(t,n.outputs['Normal'],vec.inputs[1])
  stripe=node(t,'VectorMath',-510,930);stripe.operation='DOT_PRODUCT'
  wire(t,vec.outputs[0],stripe.inputs[0]);stripe.inputs[1].default_value=(-.42,-.79,.44)
  lobes=mathnode(t,'POWER',mathnode(t,'MAXIMUM',stripe.outputs['Value'],0,-310,950),38,-120,950)
  sharp=mix(t,mathnode(t,'MULTIPLY',lobes,.135,90,940),sharp,col('fffbf4'),295,740)
  sharp=mix(t,animate(t,'Glass haze',[(978,.43),(983,.17),(990,.022)],-220,750),sharp,col('e5dfda'),70,440)
 c=mix(t,mask,soft,sharp,-40,60)
 wash=animate(t,'Amber afterglow',[(771,.26),(790,.07),(823,.045),(838,0)],-65,-230)
 wire(t,mix(t,wash,c,col('ffdbac')),out)
 return m
def plane(name,m,x,z,w,h,y):
 o=mesh(name,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,hero,(x,y,z))
 if not C.name.startswith('12'):show(o,(771,1024))
 return o
body=plate('PET • clearing front','aperture',True)
chamfer=coloranim('Polished top edge',[(771,'efe3d8'),(848,'ece5df'),(972,'eae3dd'),(987,'e5ded7')])
side=coloranim('Light guide',[(771,'ffe9cd'),(810,'ffeacb'),(838,'f5efeb'),(970,'f0ebe7'),(990,'d6c9bd')])
shell=obj('Frosted sleeve',boxdata('Sleeve',5,.178,3.7,[body,chamfer,side]),hero)
be=shell.modifiers.new('Polished radius','BEVEL');be.width=.026;be.segments=4
show(shell,(771,1024))
# Reuse real backing and internal optical assembly meshes from the supplied .blend.
with b.data.libraries.load(str(root/'assets/archive.blend'),link=False) as (source,target):
 target.objects=[n for n in source.objects if n.split('.')[0] in ['Ivory_Edges','Optical_Diffuser','Amber_Optical_Inlay','Subsurface_Optics','Optical_Film_Edge','Optical_Edges','Index_Inlay']]
for o in target.objects:
 C.objects.link(o);o.parent=hero;o.location.y=.125
 o.scale.y=.26
 if o.name.startswith('Index'):
  o.scale.y=1;o.location=(.008,.202,-.008)
  o.data.materials.clear();o.data.materials.append(flat('Tab • brushed metal','c9b09e'))
 else:
  o.data.materials.clear();o.data.materials.append(side)
 show(o,(771,1024))
plane('Printed identification',plate('Silk screen','label'),-1.52,3.15,.885,.431,-.021)
for txt,weight,x,y,w,h,c in [
 ('RHINE LAB, LLC.','Index',37,49,538,59,'362d27'),
 ('INTERNAL DATABASE','PrintNormal',37,129,384,34,'b1a49c'),
 ('NO.001','Label',40,227,366,91,'675e58'),
 ('INFO','Index',675,120,163,51,'372e28')]:
 o=typeset(txt,weight,flat('Label • '+txt,c))
 place(o,hero,-1.9625+x*.885/865,3.3655-y*.431/412,0,w*.885/865,h*.431/412)
 o.location=(o.location.x,-.024,o.location.y)
 o.rotation_euler.x=pi/2
 show(o,(771,1024))
edgeink=coloranim('Vertical emboss',[(771,'d5b699'),(817,'d0a982'),(841,'f0ebe8'),(970,'f0ebe8'),(978,'dbd0c8'),(984,'dfd6ce')])
o=typeset('RHINE LAB.LLC.','PrintBold',edgeink)
place(o,hero,0,0,0,1.94,.157)
# Optical bearing corrections on the moulded label, in Blender font units.
for fmt,delta in zip(o.data.body_format,[9,0,2,2,-7,0,2,0,1,-6,0,0,5,0]):
 fmt.kerning=delta
emboss(o)
o.location=(-2.247+o.location.y,-.005,2.354-o.location.x)
o.rotation_euler=(pi/2,pi/2,0)
show(o,(771,1024))
def turn(name,m,x,z,r,profile):
 v=[];faces=[];N=240
 for k,(rad,y) in enumerate(profile):
  for j in range(N):
   a=j*2*pi/N;v.append((r*rad*cos(a),y,r*rad*(1.083 if name in ['Rotor','Spool'] else .995)*sin(a)))
   if k:
    p=k*N+j;q=k*N+(j+1)%N
    faces.append((p-N,p,q,q-N))
 o=mesh(name,v,faces,m,hero,(x,0,z))
 if not C.name.startswith('12'):show(o,(771,1024))
 return o
C=collection('10    Registration')
for name,x,w,z,h,ink in [('Slot',-2.155,.238,5.696,.197,'ffe5a5'),('Rail print',-1.75,.32,5.27,.381,'fff1c6')]:
 a=plane(name,flat(name,ink),x,z,w,h,.011);a.parent=None
 show(a,(833,1024))
 for f in [771,833,840,965,987]:key(a,'scale',f,(1,1,smooth(f,833,840)*(1-smooth(f,965,987))))
pin=plate('Polished titanium','pin')
for i,(x,z) in enumerate([(-2.36,.14),(2.39,3.54)]):
 turn('Torx 0%d'%i,pin,x,z,.095,[(.001,-.041),(.42,-.041),(.66,-.055),(1,-.024)])
C=collection('11    Optics • lathed annuli')
for i,(x,z,r0,bore) in enumerate([(-.418,1.848,.932,.52),(1.146,2.47,.586,.305)]):
 turn(['Rotor','Spool'][i],plate('Glass & amber %d'%i,'ring%d'%i,True),x,z,r0,[(bore,-.002),(bore+.022,-.034),(.6,-.036),(.642,-.049),(.745,-.042),(.89,-.033),(.964,-.026),(1,-.003)])
C=collection('12    Decryption • contact marks')
dark=flat('Scan ink','201b1c')
for i,(x,z) in enumerate([(-2.19,3.27),(2.02,3.31),(-2.17,.42),(2.05,.40)]):
 o=plane('Finder %d'%i,dark,x,z,.075,.091,-.068);show(o,(855+i%3,955))
 for f in range(944,957):
  k=D[f]['markers'];key(o,'scale',f,(k,1,k))
p=Vector((-1.775,-.071,.54));q=Vector((1.90,-.071,3.158))
for i in range(2):
 o=plane(['Lower trace','Upper trace'][i],dark,0,0,(q-p).length,.021,-.071)
 show(o,(856,971))
 o.rotation_euler.y=-math.atan2(q.z-p.z,q.x-p.x)
 for f in range(856,972):
  intervals=D[f]['intervals']
  if len(intervals)==2:a,z=intervals[i]
  elif intervals:a,z=intervals[0];a,z=(a,.5) if i==0 else (.5,z)
  else:a=z=.5
  key(o,'scale',f,(max(.0001,z-a),1,1))
  key(o,'location',f,p.lerp(q,(a+z)/2))
pt=turn('Focus',dark,.065,1.85,.025,[(.001,-.072),(1,-.072)])
show(pt,(964,982))
for f in range(964,983):key(pt,'scale',f,(D[f]['point'],1,D[f]['point']))
