"""Cylindrical paper and live type. The label travels with the jar:
a geometry nodes modifier curves the ink onto the paper after typesetting."""
faces['Grotesk']=b.data.fonts.load(str(root/'assets/private/arial.ttf'))
faces['Grotesk BD']=b.data.fonts.load(str(root/'assets/private/arialbd.ttf'))
ivory=physical('Label / uncoated paper','faf9f9',.529,spec=.16)
saffron=physical('Label / highlighter','f4ef85',.387,spec=.18)
charcoal=physical('Label / India ink','101018',.52,spec=.056)
grey=physical('Label / small ink','42424c',.52,spec=.076)
bend,add0,source0,dest0=geometry_group('Typesetting / wrap the jar')
dest0.location=(1020,80)
lookups={}
for name,dflt in [('Cylinder radius',120),('Left side bearing',0),('Width in millimetres',18)]:
 io=bend.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
 io.default_value=dflt;lookups[name]=io.identifier
pt=add0('GeometryNodeInputPosition',-1180,-367)
split=add0('ShaderNodeSeparateXYZ',-998,-384);wire(bend,pt.outputs[0],split.inputs[0])
x=split.outputs[0];rad,dx,fac=[source0.outputs[i] for i in range(1,4)]
physical_x=mathnode(bend,'ADD',mathnode(bend,'MULTIPLY',x,fac,-659,-293),dx,-471,-239)
theta=mathnode(bend,'DIVIDE',physical_x,rad,-304,-179)
nx=mathnode(bend,'MULTIPLY',mathnode(bend,'SINE',theta,0,-86,-23),rad,66,-23)
new_x=mathnode(bend,'DIVIDE',mathnode(bend,'SUBTRACT',nx,dx,232,-23),fac,381,-23)
fall=mathnode(bend,'SUBTRACT',mathnode(bend,'COSINE',theta,0,-83,-342),1,140,-346)
new_z=mathnode(bend,'MULTIPLY',fall,rad,361,-345)
combine=add0('ShaderNodeCombineXYZ',550,-111)
for i,x in enumerate([new_x,split.outputs[1],new_z]):wire(bend,x,combine.inputs[i])
lay=add0('GeometryNodeSetPosition',766,128)
wire(bend,source0.outputs[0],lay.inputs[0]);wire(bend,combine.outputs[0],lay.inputs['Position'])
wire(bend,lay.outputs[0],dest0.inputs[0])
def ticket(p,R,lower,upper,start,turn,coverage):
 # Local Z points towards the reader. Arc dimensions are in length along
 # the paper. At the bottle's front x=0 is its optical axis.
 surface=group('Screen print',p=p)
 surface.rotation_euler=(pi/2,0,radians(turn))
 r0=R+1.52
 def band(name,x,z,w,h,stock,rise=.13):
  rad=r0+rise
  n=max(2,int(w/3))
  vs=[]
  for j in range(n+1):
   a0=(x+w*j/n)/r0
   for top in [0,1]:
    vs.append((rad*sin(a0),z+h*top,rad*cos(a0)))
  fs=[(j*2,j*2+2,j*2+3,j*2+1) for j in range(n)]
  o=mesh(name,vs,fs,stock,surface)
  for f0 in o.data.polygons:f0.use_smooth=True
  return o
 def typeface(txt,x,z,w,h,ink=charcoal,font='Grotesk BD'):
  o=text(txt,x,-z-h,w,h,ink,r0+.65,surface,font)
  mod=o.modifiers.new('Curve type around bottle','NODES');mod.node_group=bend
  for token,val in zip(lookups.values(),[r0+.65,o.location.x,o.scale.x]):mod[token]=float(val)
  o.visible_shadow=False
  return o
 k=R/145.3;v=(upper-lower)/317.
 def strip(x,z,w,h,c,offset=.225):return band('Ink',x*k,lower+z*v,k*w,v*h,c,offset)
 def caption(txt,x,z,w,h,c=charcoal,font='Grotesk BD'):
  return typeface(txt,x*k,lower+z*v,w*k,h*v,c,font)
 paper0=band('Uncoated paper',start*r0,lower,coverage*r0,upper-lower,ivory,0)
 strip(-93,235,138,47,saffron)
 strip(-93,275,138,3.26,ivory,.349)
 for x0,z0,w0,h0 in [(-48,247,11,22),(-54,257,22,9),(-25,249,7,8),(-21,261,3,6),(4,244,6,11),(17,248,7,6),(26,260,5,6)]:
  strip(x0,z0,w0,h0,ivory,.36)
 caption('HAYDN',65,268,139,19,charcoal,'Corner')
 caption('PHARMACEUTICALS',65,241,334,19,charcoal,'Corner')
 caption('Medical',65,180,164,23,saffron,'Corner')
 for j in range(2):
  caption('Lorem ipsum dolor',-74,218-j*48,55,2.5,grey)
  for i,w0 in enumerate([59,55,54,58,46,38]):
   strip(-74,212-j*48-3.89*i,w0,.67,grey)
 strip(-92,86,136,7,charcoal)
 strip(-92,36,136,1.64,charcoal)
 rng=random.Random(311)
 for i in range(86):
  if rng.random()<.42 or 2<i<6 or 74<i<78:strip(-74+i*1.138,42,1.08,30,charcoal)
  else:
   for j in range(6):
    if rng.random()>.603:strip(-74+i*1.138,42+5*j,.78,3.2,grey)
 for i,w0 in enumerate([36,28,22,30,25,34,24]):
  strip(67,157-3.96*i,w0,1.25,grey)
 caption('100 tablets',65,37,63,6.67,charcoal)
 caption('Medical',65,47,46,5.7,saffron)
 # Tangent badge has a white cross cut into a dark disk.
 a0=.609
 badge=group('First aid',sin(a0)*(r0+1.46),-(lower+88*v),cos(a0)*(r0+1.46),surface)
 badge.rotation_euler.y=a0
 disc('Field',0,0,19*k,charcoal,0,badge)
 tile('Health',0,0,8.45*k,22*k,ivory,.39,badge)
 tile('Health',0,0,22*k,8.45*k,ivory,.38,badge)
 if turn<-100:
  # A limited run with the lot stamp, and a blank band facing the key light.
  for item in layers(badge):
   item.hide_render=True;item.hide_viewport=True
 return surface
