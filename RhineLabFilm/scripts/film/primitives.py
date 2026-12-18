"""Shared Blender builders for the pilot and feature. Called inside the active shot. """
def collection(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
def obj(name,data=None,parent=None,loc=(0,0,0),mat=None):
 o=b.data.objects.new(name,data);C.objects.link(o);o.parent=parent;o.location=loc
 if mat:data.materials.append(mat)
 if data==None:o.empty_display_size=.2
 return o
def key(o,name,f,val):
 setattr(o,name,val);o.keyframe_insert(data_path=name,frame=f)
def show(o,*intervals):
 for a,z in intervals:
  for p in ('hide_render','hide_viewport'):
   for f,h in [(a-1,True),(a,False),(z,False),(z+1,True)]:key(o,p,f,h)
def mesh(name,verts,faces,m,parent=None,loc=(0,0,0)):
 me=b.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 return obj(name,me,parent,loc,m)
def rect(name,p,x,y,w,h,m,z=0):
 return mesh(name,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,p,(x-960,540-y,z))
def col(rgb):
 if type(rgb)==str:rgb=bytes.fromhex(rgb)
 return tuple((v/3294.6 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in rgb)+(1,)
def lerp(a,z,t):return a+(z-a)*t
def ramp(x,a,z):return max(0,min(1,(x-a)/(z-a)))
def smooth(x,a=0,z=1):
 t=ramp(x,a,z);return t*t*(3-2*t)
def sample(f,points):
 for (a,x),(z,y) in zip(points,points[1:]):
  if f<=z:return lerp(x,y,ramp(f,a,z))
 return points[-1][1]
def node(t,kind,x,y):
 n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def wire(t,x,y):
 if isinstance(x,b.types.NodeSocket):t.links.new(x,y)
 else:y.default_value=x
def shader(name,c='040403'):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=col(c)
 m.cycles.emission_sampling='NONE'
 t=m.node_tree;t.nodes.clear();out=node(t,'OutputMaterial',900,0);e=node(t,'Emission',640,0)
 wire(t,col(c),e.inputs[0]);wire(t,e.outputs[0],out.inputs[0])
 return m,t,e.inputs[0]
def flat(name,c='040403'):return shader(name,c)[0]
def mix(t,fac,a,z,x=350,y=0):
 n=node(t,'MixRGB',x,y)
 for i,v in enumerate([fac,a,z]):wire(t,v,n.inputs[i])
 return n.outputs[0]
def mathnode(t,op,a,z=0,x=0,y=0,cl=False):
 n=node(t,'Math',x,y);n.operation=op;n.use_clamp=cl
 wire(t,a,n.inputs[0]);wire(t,z,n.inputs[1]);return n.outputs[0]
def sep(t,v,i,x=-650,y=0):
 n=node(t,'SeparateXYZ',x,y);wire(t,v,n.inputs[0]);return n.outputs[i]
def value(t,label,x=-300,y=-280):
 n=node(t,'Value',x,y);n.label=label;return n.outputs[0]
def image(t,name,vec,x=-360,y=0):
 n=node(t,'TexImage',x,y);n.image=b.data.images.load(str(root/'assets'/name),check_existing=True);n.extension='EXTEND'
 wire(t,vec,n.inputs[0]);return n
def alpha(t,fac):
 out=t.nodes.get('Material Output');e=t.nodes.get('Emission')
 n=node(t,'MixShader',920,0);out.location=(1140,0)
 wire(t,fac,n.inputs[0]);wire(t,node(t,'BsdfTransparent',640,-240).outputs[0],n.inputs[1]);wire(t,e.outputs[0],n.inputs[2]);wire(t,n.outputs[0],out.inputs[0])
def coloranim(name,points):
 m,t,sock=shader(name)
 for f,c in points:key(sock,'default_value',f,col(c))
 return m
