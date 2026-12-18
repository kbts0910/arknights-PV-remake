"""Live F12 captions, produced from the same editable FONT objects as the film."""
# Keep every collection accessible in the main view layer, including in Tab mode.
edit=s.view_layers[0]
edit.name='Edit'
edit.use=False
plate=s.view_layers.new('Plate')
captions=s.view_layers.new('Captions')
captions.samples=96
for layer in (plate,captions):
 for child in layer.layer_collection.children:
  group=int(child.name[:2])
  child.exclude=group!=0 and (group==8)!=(layer==captions)
r.film_transparent=True
s.use_nodes=True
t=s.node_tree
t.nodes.clear()

def comp(kind,x,y,label):
 n=t.nodes.new('CompositorNode'+kind)
 n.location=x,y
 n.label=label
 return n

def calc(op,input1,input2,x,y,label):
 n=comp('Math',x,y,label)
 n.operation=op
 n.use_clamp=True
 wire(t,input1,n.inputs[0])
 wire(t,input2,n.inputs[1])
 return n.outputs[0]

def gamma(image,power,x,label):
 n=comp('Gamma',x,340,label)
 wire(t,image,n.inputs[0])
 n.inputs[1].default_value=power
 return n.outputs[0]

def over(image,ink,factor,x,label):
 n=comp('MixRGB',x,340,label)
 for i,v in enumerate((factor,image,ink)):wire(t,v,n.inputs[i])
 return n.outputs[0]

base=comp('RLayers',-1080,340,'Scene')
base.layer=plate.name
bg=comp('AlphaOver',-790,340,'Porcelain')
bg.inputs[1].default_value=col('eae5e2')
wire(t,base.outputs['Image'],bg.inputs[2])
matte=comp('RLayers',-1080,-140,'Native text')
matte.layer=captions.name
coverage=matte.outputs['Alpha']
blur=comp('Blur',-790,-300,'Soft halo')
blur.filter_type='GAUSS'
blur.size_x=blur.size_y=8
wire(t,coverage,blur.inputs[0])
shade=calc('MULTIPLY',blur.outputs[0],1.43,-565,-280,'Density')
shade=calc('POWER',shade,.84,-335,-280,'Falloff')
opacity=calc('POWER',coverage,.87,-335,30,'Edge coverage')
image_out=gamma(bg.outputs[0],1/2.2,-540,'Display space')
image_out=over(image_out,(0,0,0,1),shade,-95,'Shadow')
image_out=over(image_out,(1,1,1,1),opacity,135,'White ink')
image_out=gamma(image_out,2.2,370,'Scene linear')
wire(t,image_out,comp('Composite',605,340,'Final').inputs[0])
