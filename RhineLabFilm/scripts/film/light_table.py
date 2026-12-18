"""Blender node recipes shared by specimen photography and flying laminates."""
def cap_shader(mat,source,level=1,ink='eae7e0',alpha=1):
 m,t,out=shader(mat,ink)
 normal=node(t,'NewGeometry',-1110,98).outputs['Normal']
 uv=node(t,'VectorMath',-882,60);uv.operation='MULTIPLY_ADD'
 wire(t,normal,uv.inputs[0]);uv.inputs[1].default_value=(.498,.498,.498);uv.inputs[2].default_value=(.5,.5,.5)
 n=image(t,'film/surfaces/'+source+'.png',uv.outputs[0],-631,137)
 a=n.outputs[0] if level==1 else mix(t,level,col(ink),n.outputs[0],-289,143)
 wire(t,a,out)
 if alpha!=1:lighting(m,t,variable(t,alpha,'Exposure'))
 return m
def scan(mat,start,end,axis=1,slope=1.,width=.045):
 # A frontal registration light sweeps over the geometry in screen space.
 t=mat.node_tree
 n=node(t,'TexCoord',-1383,-231).outputs['Window']
 u=sep(t,n,axis,-1157,-310)
 head=variable(t,[(start,1.09),(end,-.09)],'Readout',-1109,-699)
 gain=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',u,head,-825,-350),1/width,-599,-382,True)
 lighting(mat,t,gain)
 return mat
def radial(name,p,x,y,w,h,c0,c1,power,opacity,z):
 m,t,out=shader(name,c0)
 co=node(t,'TexCoord',-1307,100).outputs['Generated']
 n=node(t,'VectorMath',-1017,106);n.operation='DISTANCE';wire(t,co,n.inputs[0]);n.inputs[1].default_value=(.5,.5,.5)
 u=mathnode(t,'MULTIPLY',n.outputs['Value'],2,-800,104,True)
 powr=mathnode(t,'POWER',u,power,-566,109)
 wire(t,mix(t,powr,col(c0),col(c1)),out)
 if opacity!=1:
  lighting(m,t,mathnode(t,'MULTIPLY',variable(t,opacity,'Dimming',-381,-473),mathnode(t,'SUBTRACT',1,powr,-264,-156,True),126,-235))
 return tile(name,x,y,w,h,m,z,p)
def add_reflection(parent,x,line,squash,copy_gain,fog='d7d1c8',z=0):
 # Mirror linked meshes around the ground, then fade with camera height.
 mirror=group('Ground glass • reflection',0,line*(1+squash),z,parent.parent)
 mirror.scale.y=-squash
 dup=clone_tree(parent,mirror)
 for attr in ('location','rotation_euler','scale'):setattr(dup,attr,getattr(parent,attr))
 cache={}
 for item in layers(dup):
  if item.type not in ('MESH','CURVE','FONT'):continue
  for i,slot in enumerate(item.material_slots):
   m=slot.material
   if not m:continue
   if m not in cache:
    k=m.copy();cache[m]=k;k.name='Reflected / '+m.name
    t=k.node_tree;e=t.nodes['Emission'];ink=e.inputs[0]
    v=node(t,'TexCoord',-489,716).outputs['Window']
    q=sep(t,v,1,-220,643)
    ramp=mixlist(t,q,[(1-(line+147)/1080,0),(1-(line+85)/1080,.33*copy_gain),(1-line/1080,copy_gain)],0,726)
    if ink.links:source=ink.links[0].from_socket
    else:source=tuple(ink.default_value)
    paint_=mix(t,ramp,col(fog),source,346,471)
    wire(t,paint_,ink)
    # No hard reflection if the original is transparent.
    if not t.nodes.get('Add Shader'):lighting(k,t,mathnode(t,'MULTIPLY',ramp,1.7,257,-341,True))
   slot.link='OBJECT';slot.material=cache[m]
 return mirror
