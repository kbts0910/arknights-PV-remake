"""First opening. The carrier and both spools turn together on the ruled ground.
Only the lens, two axes and size of the mechanism are animated. A pinhole
calibration uses the 68-unit graduations and the two polished annular edges.
"""
night=False
s['view_frame']=1191
haze('eae5e2')
lens(d=4000)
shutter(.22)
s.cycles.transparent_max_bounces=52
section('01    Bearing constraints')
pivot=group('Table / tilt')
wheel=group('Table / azimuth',p=pivot)
primary=group('Drive / centre',-6.64,22.96,0,wheel)
spindle=group('Follower / inclined seat',615,-196.4,0,wheel)
spindle.rotation_euler=(-radians(4.01),radians(.572),0)
track={int(f):pose for f,pose in read('film/turntable.json').items()}
for f,(gx,gy,tilt,phi,k,d) in track.items():
 shift(pivot,f,gx,gy);size(pivot,f,k)
 rot(pivot,f,-tilt);rot(wheel,f,0,0,-phi)
 if f==lo or f>=1300:
  key(cam,'location',f,(960,-540,d))
  key(cam.data,'lens',f,d*36/1920)
 speed=sample(f,[(1025,.09),(1058,.06),(1088,.05),(1110,.221),(1137,.155),(1302,.218),(1306,.298),(1309,.401)])
 key(r,'motion_blur_shutter',f,speed)
run('film/rotor_mesh.py')
def keypaint(t,keys,x,y,label):
 n=node(t,'RGB',x,y);n.label=label
 for f,c in keys:key(n.outputs[0],'default_value',f,col(c))
 return n.outputs[0]
def exposure(v0,v1,early=None):
 if early==None:early=v0
 return [(1025,early),(1048,early),(1059,v0),(1088,v0),(1098,lerp(v0,v1,.067)),
 (1106,lerp(v0,v1,.242)),(1116,lerp(v0,v1,.591)),(1128,lerp(v0,v1,.842)),(1147,lerp(v0,v1,.943)),(1166,v1)]
def graded(name,open_c,end_c,opacity=1,early=None):
 m,t,out=shader(name,open_c)
 wire(t,mix(t,variable(t,exposure(0,1,early),'Angle',-670,120),col(open_c),col(end_c)),out)
 if opacity!=1:lighting(m,t,variable(t,opacity,'Coverage'))
 return m
section('02    Ruler & work surface')
def grating(width,tag):
 # The heavy ruling ends precisely at the outline of the sleeve.
 m,t,out=shader('Table / '+tag,'eae5e2')
 n=node(t,'TexCoord',-2460,30);n.object=bed
 bars=[]
 for j in (0,1):
  a=sep(t,n.outputs['Object'],j,-2170,40-j*330)
  a=mathnode(t,'MULTIPLY',a,pi/68,-1920,70-j*330)
  a=mathnode(t,'COSINE',a,0,-1720,70-j*330)
  bars.append(mathnode(t,'ABSOLUTE',a,0,-1520,70-j*330))
 line=mathnode(t,'LESS_THAN',mathnode(t,'MINIMUM',*bars,-1310,70),sin(width*pi/136),-1100,70)
 # The falloff starts near the optical centre, then pulls out into the corners.
 v=node(t,'TexCoord',-2350,-773).outputs['Window']
 d=node(t,'VectorMath',-2110,-772);d.operation='DISTANCE';wire(t,v,d.inputs[0]);d.inputs[1].default_value=(.503,.501,0)
 fade=mixlist(t,d.outputs[1],[(.0,1.),(.34,1.),(.5,.92),(.76,.632)],-1560,-490)
 mask=mixlist(t,d.outputs[1],[(.03,1),(.21,.913),(.34,.53),(.5,.117),(.666,0)],-1620,-828,'EASE')
 mask=mathnode(t,'ADD',mask,variable(t,[(1105,0),(1111,.012),(1116,.11),(1120,.267),(1125,.626),(1134,1)],'Falloff',-1420,-1095),-1180,-740,True)
 lum=variable(t,[(1098,0),(1104,.025),(1110,.134),(1115,.27),(1120,.45),(1125,.668),(1130,.83),(1136,.934),(1149,.966),(1166,1)],'Grid density',-1150,-426)
 v=mathnode(t,'MULTIPLY',lum,mathnode(t,'MULTIPLY',mask,fade,-930,-656),-684,-369)
 base=keypaint(t,[(1025,'ebe6e3'),(1087,'ebe6e3'),(1110,'e9e4df'),(1124,'e7e3dd'),(1136,'e4e0da'),(1147,'e3dfd9'),(1166,'e0dcd5'),(1190,'dedad3')],-712,407,'White stock')
 wire(t,mix(t,mathnode(t,'MULTIPLY',line,v,-443,-51),base,col('aaa7a5'),110,60),out)
 return m
outline=[(-380,-545),(326,-545),(326,-426),(899,-426),(899,298),(394,298),(394,456),(-380,456)]
# A rear projection table. Pulses in the holes of the spools can sit
# below the engraved datum while parallax still reads zero at that datum.
bed=group('Back projection / datum',p=wheel)
for f,(gx,gy,tilt,phi,k,d) in track.items():
 inv=Matrix.Rotation(radians(phi),3,'Z') @ Matrix.Rotation(radians(tilt),3,'X')
 eye=inv @ (Vector((960-gx,gy-540,d))/k)
 ext=174/eye.z
 key(bed,'location',f,(-ext*eye.x,-ext*eye.y,-174))
 size(bed,f,1+ext)
grid=tile('Reference field',0,0,7900,7900,grating(5.42,'Fine pitch'),-.12,bed)
grid2=poly('Working area',outline,grating(8.31,'Heavy pitch'),0,bed)
# Keep the ruled sheet below the solid and off the front sleeve during loading.
for v in [grid,grid2]:show(v,(1098,hi))
guide=glass('695e5e',[(1025,.23),(1045,.322),(1051,.29),(1056,.274),(1117,.283),(1140,.163),(1180,.194)],'Outline')
stroke('Carrier / die line',outline,guide,1.42,0,wheel,True)
run('film/sleeve.py')
run('film/acetate.py')
run('film/pawls.py')
run('film/leader.py')
run('film/refraction.py')
