"""Blender native text. All glyphs come from packed vector fonts at evaluation time."""
copybook=read('letters.json')
faces={k:b.data.fonts.load(str(root/'assets'/'private'/f'Visit-{k}.otf'))
       for k in ('Normal','Medium','DemiBold','Bold','Label','Index','Reverse','Corner')}
faces['Display']=b.data.fonts.load(str(root/'assets/private/Novecentosanswide-DemiBold.otf'))
faces['Chinese']=b.data.fonts.load(str(root/'assets/private/NotoSansSC-Medium.ttf'))

for k in ('Normal','Bold'):
 faces['Print'+k]=b.data.fonts.load(str(root/'assets/private'/f'Novecentosanswide-{k}.otf'))

for k,face in faces.items():
 if k!='Chinese':face.name='Novecento • '+k

def geometry_group(name):
 g=b.data.node_groups.new(name,'GeometryNodeTree')
 for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def add(kind,x,y):
  n=g.nodes.new(kind);n.location=(x,y);return n
 return g,add,add('NodeGroupInput',-750,150),add('NodeGroupOutput',580,150)

# Text supplies a face material index per character. The modifier only hides
# unrevealed indices. The original string remains editable in Tab mode.
typing,add,src,dst=geometry_group('Typewriter • character slots')
count=typing.interface.new_socket(name='Visible characters',in_out='INPUT',socket_type='NodeSocketInt')
count.min_value=0
idx=add('GeometryNodeInputMaterialIndex',-730,-80)
cut=add('GeometryNodeDeleteGeometry',50,150);cut.domain='FACE'
cmp=add('FunctionNodeCompare',-360,-70);cmp.data_type='INT';cmp.operation='GREATER_EQUAL'
link=typing.links.new
link(src.outputs[0],cut.inputs[0]);link(idx.outputs[0],cmp.inputs[2]);link(src.outputs[1],cmp.inputs[3])
link(cmp.outputs[0],cut.inputs[1]);link(cut.outputs[0],dst.inputs[0])
def typewriter(o,at):
 mod=o.modifiers.new('Typing','NODES');mod.node_group=typing
 frames=[at(i) for i in range(len(o.data.body))]
 for f in sorted(set(frames+[min(frames)-1])):
  reveal(o,f,sum(x<=f for x in frames))

def reveal(o,f,n):
  mod=o.modifiers['Typing']
  mod[count.identifier]=n
  mod.keyframe_insert(data_path='["'+count.identifier+'"]',frame=f)

def typeset(text,weight,material,shear=0,center=False,animated=False):
 d=b.data.curves.new(text,'FONT');d.font=faces[weight];d.body=text
 d.shear=shear;d.resolution_u=8;d.align_x='CENTER' if center else 'LEFT'
 if animated or isinstance(material,list):
  for i,fmt in enumerate(d.body_format):
   d.materials.append(material[i] if isinstance(material,list) else material)
   fmt.material_index=i
 else:d.materials.append(material)
 o=obj(text,d)
 b.context.view_layer.update()
 return o

def place(o,parent,x,y,z,w,h,spacing=0,center=False):
 # Measure actual ink, including side-bearings, in Blender font units.
 x0,y0,_=o.bound_box[0];x1,y1,_=o.bound_box[6]
 if not x1>x0 or not y1>y0:raise ValueError(o.name)
 sy=h/(y1-y0);gap=(len(o.data.body)-1)*spacing
 sx=(w-gap)/(x1-x0) if w else sy
 o.data.space_character=1+2*spacing/sx
 o.scale=(sx,sy,1);o.parent=parent
 if center:o.location=(x-(x0+x1)*sx/2,y-(y0+y1)*sy/2,z)
 else:o.location=(x-x0*sx,y-y1*sy,z)
 return o

def letters(k,px,py,w,h,span,m=black,txt='',p=hud,z=3,at=None,spacing=0):
 text=txt or copybook[k]['text']
 weight={'thin':'Medium','bold':'DemiBold','heavy':'Bold'}[k] if txt else copybook[k]['weight']
 center=k=='permission'
 o=typeset(text,weight,m,animated=at is not None,center=center)
 place(o,p,px-960+(w/2 if center else 0),540-py-(h/2 if center else 0),z,w,h,spacing,center)
 tune_latin(o,k,text,spacing)
 if at:typewriter(o,at)
 show(o,*span)
 return o

def emboss(o):
 g,add,a,z=geometry_group('Edge relief')
 join=add('GeometryNodeJoinGeometry',290,30)
 link=g.links.new;link(a.outputs[0],join.inputs[0])
 for i,(dx,dy,ink) in enumerate([(0,.029,'fffdf9'),(0,-.024,'fffdf9'),(-.026,0,'ac9d96'),(.021,0,'b9aba4')]):
  mat=add('GeometryNodeSetMaterial',-410,-300*i)
  mat.inputs['Material'].default_value=coloranim('Relief',[(970,'f0eae8'),(982,ink)])
  off=add('GeometryNodeTransform',-100,-300*i)
  off.inputs['Translation'].default_value=(dx,dy,-.001*(1+i))
  link(a.outputs[0],mat.inputs[0]);link(mat.outputs[0],off.inputs[0]);link(off.outputs[0],join.inputs[0])
 link(join.outputs[0],z.inputs[0])
 o.modifiers.new('Stamped plastic','NODES').node_group=g

run('latin.py')
