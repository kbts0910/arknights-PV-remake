"""The two laboratory sets use the same horizontal film gate and light rigs."""
vials=scene_name=='infusion'
cam.data.type='PERSP';cam.data.sensor_fit='HORIZONTAL'
s.cycles.max_bounces=12
s.cycles.transmission_bounces=12
s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=5
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.021
s.cycles.adaptive_min_samples=6
s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
s.cycles.sample_clamp_indirect=5
s.cycles.filter_width=1.12
s['view_frame']=6713 if vials else 6840
def texture_nodes(name,color):
 m=b.data.materials.new(name)
 m.diffuse_color=col(color);m.use_nodes=True;m.cycles.emission_sampling='NONE'
 t=m.node_tree;t.nodes.clear()
 out=node(t,'OutputMaterial',865,23)
 return m,t,out
def physical(name,color,rough=.31,metal=0,coat=0,spec=.5):
 m,t,out=texture_nodes(name,color)
 n=node(t,'BsdfPrincipled',410,190)
 for k,v in [('Base Color',col(color)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.124),('Specular IOR Level',spec)]:wire(t,v,n.inputs[k])
 wire(t,n.outputs[0],out.inputs[0]);return m
def enamel(name,color,rough=.03,ior=1.465,shadow='eeeae5',depth=7):
 # Leave a coloured shadow beneath clear material. Gloss and refraction are
 # traced normally on the camera side of each of the curved glass walls.
 m,t,out=texture_nodes(name,color)
 n=node(t,'BsdfGlass',-580,270);wire(t,col(color),n.inputs['Color'])
 n.inputs['Roughness'].default_value=rough;n.inputs['IOR'].default_value=ior
 path=node(t,'LightPath',-1400,-38)
 distance=mathnode(t,'GREATER_THAN',path.outputs['Ray Depth'],depth,-1130,-412)
 relief=mathnode(t,'MAXIMUM',path.outputs['Is Shadow Ray'],distance,-810,-142)
 tr=node(t,'BsdfTransparent',-327,-146)
 wire(t,col(shadow),tr.inputs[0])
 both=node(t,'MixShader',16,88);wire(t,relief,both.inputs[0])
 wire(t,n.outputs[0],both.inputs[1]);wire(t,tr.outputs[0],both.inputs[2])
 wire(t,both.outputs[0],out.inputs[0]);return m
def softbox(label,xyz,aim,w,h,power,hex='ffffff',spec=1,diffuse=1):
 data=b.data.lights.new(label,'AREA')
 data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=power
 data.color=col(hex)[:3]
 o=obj(label,data,None,xyz)
 if not spec:o.visible_glossy=False
 if not diffuse:o.visible_diffuse=False
 o.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
 return o
def flag(label,xyz,aim,w,h,c,power):
 m,t,out=shader(label,c)
 t.nodes['Emission'].inputs[1].default_value=power
 o=tile(label,xyz[0],-xyz[1],w,h,m,xyz[2])
 o.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('Z','Y').to_euler()
 o.visible_shadow=False;o.visible_camera=False
 return o
def knurled(label,p,rr,z1,z2,depth,number,material):
 profile=[(rr-1.5,z1),(rr,z1+1.9),(rr,z2-1.9),(rr-1.5,z2)]
 o=spin_mesh(label,profile,material,p,n=number*8,loop=False)
 for vert in o.data.vertices:
  d=vert.index%8
  f=(0,.07,.27,.98,1,.97,.27,.07)[d]
  gain=1-f*depth/rr
  vert.co.x*=gain;vert.co.y*=gain
 return o
def film_gate():
 section('09    Film gate / print')
 # Negative Z is forward in camera coordinates. Distance follows the lens
 # so on-screen typography remains fixed regardless of focal length.
 q=group('Viewfinder',p=cam)
 for f,d,sx,sy in gate_motion:
  key(q,'location',f,((sx-.5)*1920*.024,(sy*1920+540)*.024,-d*.024))
 q.scale=(.024,)*3
 letterbox(144,148 if vials else 147,q,0)
 return q
def primary(o):
 for it in layers(o):
  if it.type!='EMPTY':
   it.visible_diffuse=False;it.visible_volume_scatter=False
   it.visible_glossy=False;it.visible_transmission=False;it.visible_shadow=False
gate_motion=[]
run('film/vials.py' if vials else 'film/pills.py')
