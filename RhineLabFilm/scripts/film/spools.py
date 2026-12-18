"""Second visit to the table under a low, moving strip light.
The mechanical profiles, ribbon and registration fingers are the ones
used for the day exposure. Re-index the bearings on the actual reversed
fields. Each repeated frame has a stationary camera of its own.
"""
night=True
s['view_frame']=7487
haze('000000')
lens(d=4000)
shutter(.155)
s.cycles.transparent_max_bounces=56
s.cycles.min_transparent_bounces=44
s.cycles.pixel_filter_type='BOX'
section('01    Bearing constraints')
pivot=group('Table / tilt')
wheel=group('Table / azimuth',p=pivot)
primary=group('Drive / centre',-6.64,22.96,0,wheel)
spindle=group('Follower / inclined seat',615,-196.4,0,wheel)
spindle.rotation_euler=(-radians(4.01),radians(.572),0)
track={int(f):v for f,v in read('film/transfer.json').items()}
for f,(gx,gy,tilt,phi,k,d) in track.items():
 shift(pivot,f,gx,gy);size(pivot,f,k)
 rot(pivot,f,-tilt);rot(wheel,f,0,0,-phi)
 # Hard cuts are not part of one swept exposure.
 speed=.12 if f<7525 else .164 if 7531<=f<=7549 else .125 if 7586<=f<=7655 else .011
 if f in (7525,7526,7527,7528,7529,7530,7550,7552,7553,7561,7562,7563,7583,7584,7585):speed=.001
 key(r,'motion_blur_shutter',f,speed)
run('film/rotor_mesh.py')
def exposure(a,b0,c=None):
 if c==None:c=a
 return [(7439,c),(7450,a),(7463,lerp(a,b0,.46)),(7473,lerp(a,b0,.8)),(7486,b0)]
def change(a,d):
 return [(7525,a),(7526,d),(7529,d),(7530,a),(7552,a),(7553,d),(7560,d),(7561,a),
         (7562,d),(7582,d),(7583,a),(7584,d)]
def signal(a,b0,c):
 # Separate optical densities for a front-on case, the rising bank
 # and the reverse angle. Both lamp modes also exist on single fields.
 return [(7439,a),(7451,a),(7457,lerp(a,b0,.117)),(7464,lerp(a,b0,.392)),
         (7472,lerp(a,b0,.733)),(7487,b0),*change(b0,c)]
def keypaint(t,keys,x,y,label):
 n=node(t,'RGB',x,y);n.label=label
 for f,c in keys:key(n.outputs[0],'default_value',f,col(c))
 return n.outputs[0]
def animate_color(name,open_c,side,reverse,opacity=1):
 m,t,out=shader(name,side)
 wire(t,keypaint(t,[(7439,open_c),(7451,open_c),(7485,side),*change(side,reverse)],-218,212,'Polarity'),out)
 if opacity!=1:lighting(m,t,variable(t,opacity,'Transmission'))
 return m
def mul(t,a,b0,x,y,cl=False):
 return mathnode(t,'MULTIPLY',a,b0,x,y,cl)
def ruling(t,coord,width,x,y):
 bars=[]
 for j in (0,1):
  a=sep(t,coord,j,x,y-j*380)
  a=mul(t,a,pi/68,x+187,y-j*380)
  a=mathnode(t,'COSINE',a,0,x+372,y-j*380)
  bars.append(mathnode(t,'ABSOLUTE',a,0,x+558,y-j*380))
 v=mathnode(t,'MINIMUM',*bars,x+761,y-155)
 return mathnode(t,'LESS_THAN',v,sin(width*pi/136),x+944,y-157)
section('02    Ruler & work surface')
outline=[(-380,-545),(326,-545),(326,-426),(899,-426),(899,298),(394,298),(394,456),(-380,456)]
bed=group('Back projection / datum',p=wheel)
eye_mark=group('Eye / in table coordinates',p=wheel)
for f,(gx,gy,tilt,phi,k,d) in track.items():
 inv=Matrix.Rotation(radians(phi),3,'Z') @ Matrix.Rotation(radians(tilt),3,'X')
 eye=inv @ (Vector((960-gx,gy-540,d))/k)
 key(eye_mark,'location',f,eye)
 ext=174/eye.z
 key(bed,'location',f,(-ext*eye.x,-ext*eye.y,-174))
 size(bed,f,1+ext)
def lighting_grid(w):
 m,t,out=shader('Graticule / '+str(w),'121214')
 v=node(t,'TexCoord',-2450,80);v.object=bed
 line=ruling(t,v.outputs['Object'],w,-2180,474)
 light=variable(t,[(7448,.0),(7457,.021),(7465,.102),(7470,.212),(7477,.57),(7487,1.),(7525,1.),(7549,.688),*change(.688,.96)[4:]],'Projector',-950,-161)
 # Large area light at the far end of the table; the grid falls off
 # independently near the carrier and towards the edge of the gate.
 c=node(t,'VectorMath',-1845,-842);c.operation='DISTANCE';wire(t,v.outputs['Window'],c.inputs[0])
 for f,a in [(7439,.81),(7518,.81),(7534,.714),(7552,.62),*change(.62,.171)[5:]]:
  key(c.inputs[1],'default_value',f,(a,.694,0))
 fade=mixlist(t,c.outputs[1],[(0,1.),(.166,.701),(.302,.438),(.439,.239),(.63,.111),(.827,.019),(.996,.0)],-1437,-802,'EASE')
 intensity=mul(t,mul(t,line,light,-611,228),fade,-386,72)
 wire(t,mix(t,intensity,col('000000'),col('3e3938') if w>5 else col('262225')),out)
 return m
grid=tile('Grid / perimeter',0,0,7600,7600,lighting_grid(4.38),-.12,bed)
grid2=poly('Grid / projection',outline,lighting_grid(6.23),0,bed)
for o in [grid,grid2]:show(o,(7452,hi))
run('film/edgeprint.py')
guide=steel_line('f8f8f8','Carrier / polished edge',.83,.36)
stroke('Carrier / die line',outline,guide,1.24,0,wheel,True)
run('film/lucite.py')
run('film/acetate.py')
run('film/pawls.py')
run('film/leader.py')
base_edges()
darkbox()
contact_print()
wedge()
run('film/transfer.py')
