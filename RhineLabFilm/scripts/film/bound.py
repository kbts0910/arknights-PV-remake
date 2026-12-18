"""The archive as a ruled three-dimensional lemniscate. One cartridge master."""
from mathutils import Matrix, Quaternion, Vector
run('film/light_table.py')
run('film/skylight.py')
s['view_frame']=5726
for f,word in [(5176,'From the expedition'),(5224,'Track the spines'),(5286,'Above the binding'),(5334,'Pull back'),(5405,'Rhine Lab'),(5460,'Service departments'),(5922,'Dissolve')]:tag(f,word)
s.cycles.transparent_max_bounces=28;s.cycles.min_transparent_bounces=24
lens(d=1710);shutter(.42);cam.rotation_mode='QUATERNION'
# In the camera view the path follows the corporate contour, while two
# opposite changes of height keep the crossover physically separated.
path=V['contour'][:-1]
def point(t):
 u=(t%1)*len(path);i=int(u);q=u-i
 a=path[i];d=path[(i+1)%len(path)]
 return Vector(((lerp(a[0],d[0],q)-155)*2.936,-(lerp(a[1],d[1],q)-71.48)*2.951,-107*sin(t*tau)))
def basis(t):
 p=point(t)
 tangent=(point(t+.0032)-point(t-.0032)).normalized()
 normal=Vector((-tangent.y,tangent.x,0)).normalized()
 up=tangent.cross(normal).normalized()
 return p,tangent,normal,up
section('01    Archive / glass jacket')
prototype=C
# White skylights, amber absorption, a softly printed contact in the centre.
def laminate():
 m,t,out=shader('Polycarbonate / directional absorption','d4bfa3')
 xyz=node(t,'TexCoord',-2082,128).outputs['Generated']
 g=node(t,'NewGeometry',-2159,1047)
 sq=node(t,'VectorMath',-1856,229);sq.operation='MULTIPLY';wire(t,xyz,sq.inputs[0])
 sq.inputs[1].default_value=(1,1,0)
 radius=node(t,'VectorMath',-1667,199);radius.operation='DISTANCE';wire(t,sq.outputs[0],radius.inputs[0]);radius.inputs[1].default_value=(.5,.5,0)
 grad=mixlist(t,radius.outputs['Value'],[(0,.0),(.23,.015),(.38,.098),(.468,.31),(.572,.526),(.707,.722)],-1401,183)
 lamp=node(t,'VectorMath',-1795,1227);lamp.operation='DOT_PRODUCT'
 wire(t,g.outputs['Normal'],lamp.inputs[0]);lamp.inputs[1].default_value=(-.674,-.432,.31)
 up=mathnode(t,'MULTIPLY_ADD',lamp.outputs['Value'],.439,-1552,1219,True);up.node.inputs[2].default_value=.501
 x=sep(t,g.outputs['Position'],0,-1810,823)
 fall=mathnode(t,'MULTIPLY_ADD',x,.001074,-1463,846,True);fall.node.inputs[2].default_value=.45
 glint=mix(t,.33,up,fall,-1168,871)
 c=mix(t,glint,col('8c6354'),col('dabe89'),-850,701)
 k=variable(t,[(5190,.081),(5218,.042),(5230,.048),(5240,.643),(5257,.237),(5288,.059),(5310,.015),(5334,.087),(5349,.319),(5356,.251),(5364,.083),(5372,.202),(5390,.067),(5410,.065)],'Opal',-990,357)
 bright=mix(t,k,c,col('f7eee1'),-600,392)
 side=sep(t,xyz,2,-876,-96)
 rim=mixlist(t,side,[(0,.0),(.095,.118),(.376,.349),(.573,.512),(.965,.122),(1,.0)],-541,-65)
 weight=mathnode(t,'MAXIMUM',rim,grad,-245,184)
 k0=variable(t,[(5218,.582),(5228,.52),(5237,.52),(5334,.667),(5383,1)],'Edge softening',-225,50)
 weight=mathnode(t,'MULTIPLY',weight,k0,-32,76)
 rimx=sep(t,xyz,0,-1260,-445)
 rimy=sep(t,xyz,1,-1260,-703)
 shadow=mixlist(t,rimx,[(0,.474),(.16,.368),(.63,.027),(1,.00)],-920,-478)
 soft=mixlist(t,rimy,[(0,.019),(.57,.002),(.97,.334)],-922,-795)
 soft0=mathnode(t,'ADD',shadow,soft,-571,-622)
 tint=variable(t,[(5216,.197),(5253,.378),(5319,.052),(5368,.408),(5406,.46)],'Louvre',-543,-890)
 sky=mathnode(t,'MULTIPLY',soft0,tint,-302,-547)
 shore=mix(t,sky,bright,col('fffaed'),-24,-421)
 edge=mix(t,weight,shore,col('fffef3'),245,305)
 studio_key(m,t,g,edge,weight,out)
 return m
lid=laminate()
oxide_body=block('Optical case',0,0,96.8,69.1,3.59,lid,0,None,.754,3)
edge=glass('f3e5cc',.28)
cover=glass('f9eedc',.215)
for z in (-1.973,1.973):
 border('Rolled lip',-47.6,-33.82,95.2,67.64,cover,.462,z)
 border('Interior score',-45.7,-32.15,91.4,64.3,edge,.204,z)
section('01a    Rolled edges')
lips=C
for o0 in prototype.objects:
 if o0!=oxide_body:lips.objects.link(o0)
# Close-up insert, linked on every frame of the moving stack.
section('02    Archive / nickel, tabs and live type')
detail=C
pins=cap_shader('Nickel','steel',.881,'ede6de')
nut=glass('f9f5ed',.675)
for x,y in [(-45,31.3),(44.85,-31.2)]:
 for sign in [-1,1]:
  disc('Nickel seat',x,y,1.921,'e8e1d4',1.86*sign,segments=18)
  head=sphere('Polished stud',(x,-y,1.93*sign),1.642,pins,u=16,v=12);head.scale.z=.335
  orbit('Recess',x,y,1.27,nut,.17,2.35*sign,n=22)
close=C
section('02b    Archive / research inventory')
printed=C
block('Pull tab',-43.6,-33.11,5.41,2.97,4.16,'ede6dc',0,None,.253)
tile('Docket',-29.21,-24.74,17.8,7.79,glass('eee9df',.416),1.927)
text('RHINE LAB, LLC.',-36.46,-28,13.64,1.38,'3c3632',2.129,None,'Index')
text('INTERNAL DATABASE',-36.47,-26,9.74,.75,'aea198',2.061,None,'PrintNormal')
text('NO.001',-36.45,-23.9,9.431,2.25,'392f29',2.129,None,'Label')
text('INFO',-24.74,-26,2.53,.793,'9f8d7c',2.061,None,'Index')
o=text('RHINE LAB.LLC.',-46.38,-9,36.56,2.48,'eee5d6',1.963,None,'PrintBold')
o.rotation_euler.z=-pi*.5
binding=group('Contact / serial',-32,34.7)
binding.rotation_euler.x=-pi*.5
tile('Sticker',0,0,19,3.11,'eeeae5',.245,binding)
text('RHINE LAB.LLC.',-8.41,-1.1,9,1.052,'998573',.303,binding,'DemiBold')
text('NO.001',-8.41,.23,5,.805,'88786c',.303,binding,'Label')
for i in range(12):
 tile('Contacts',-37+i*1.066,-1.11,.628,2.33,'f7f2e9',-1.944)
for c in [prototype,detail,printed,lips]:s.collection.children.unlink(c)
section('03    Spine / one full twist')
run('film/helical.py')
run('film/dolly.py')
section('04    Legend / service departments')
run('film/service.py')
