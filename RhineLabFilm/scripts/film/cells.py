"""Two optical paths. The engraved scale stays sharp during a rack through the specimen."""
clear()
s['view_frame']=6958
s['optical_composite']=True
for f,label in [(6886,'Sample'),(6909,'Target'),(6924,'Delete'),(6946,'LAB-1'),(6978,'Bright field')]:tag(f,label)
section('01   Live cell • focus stage')
tissue_name=C.name
run('film/microscope.py')
section('02   Glass • scratches')
dust_name=C.name
def dustmask():
 m,t,out=shader('Abrasion','d2d2d2')
 uv=node(t,'TexCoord',-1190,150).outputs['Generated']
 n=image(t,'film/surfaces/dust.png',uv,-930,150)
 n.image.colorspace_settings.name='Non-Color'
 a=mathnode(t,'MULTIPLY',n.outputs[0],.061,-285,130,True)
 alpha(t,a)
 return m
abrasion=tile('Scratches',960,540,2200,1050,dustmask(),32)
for f in range(6886,7017,4):
 x,y=round(960+randomizer.uniform(-110,120)),round(540+randomizer.uniform(-110,110))
 for t0 in (f,f+3):shift(abrasion,t0,x,y)
section('03   SEM • focus independent')
scale_name=C.name
for name,fn in [('Tag','ariblk'),('Sem','segoeui'),('Roman','times')]:faces[name]=b.data.fonts.load(str(root/f'assets/private/{fn}.ttf'))
scale=group('Scale',618,818,11)
plate('Legend base',0,0,642,35,'010101',0,scale)
for literal,x,y,w,h in [
 ('LAB_01',28,3.6,42,10),('Mag=',28,20,34,11),('400X',93,19.8,31,9.5),
 ('EHT=',178,2.8,33,9.4),('1.00kV',221,2.8,40,9.25),('WD=',178,19.7,31,9.5),('5.00mm',221,19.7,48,9.5),
 ('Signal A=  SE2',331,2.6,86,11.6),('FIB Imaging=  SEM',331,19.7,113,11.8),('40 µm',531,2.6,38,11.5)]:
 text(literal,x,y,w,h,'cbcbcb',1,scale,'Sem')
stroke('40 µm',[(495,23.3),(605,23.3)],'cccccc',1.2,1,scale)
for x in (495,605):plate('Tick',x-.5,19,1,8,'cccccc',1.3,scale)
# A two-pulse loss of register on the measurement plate.
for f,x,y in [(6886,618,818),(6896,618,818),(6899,644,824),(6906,649,828),(6911,618,818),(7016,618,818)]:shift(scale,f,x,y)
for f,v in [(6886,.91),(6896,1),(6905,.91),(6911,1)]:size(scale,f,v)
def exposure(pts):
 return [(f,q/3294.6 if q<=10 else ((q/255+.055)/1.055)**2.4) for f,q in pts]
identifier=glass('ffffff',exposure([(6892,0),(6897,64),(6901,109),(6904,212),(6906,255)]),'File identifier')
locus=group('Redacted legend',1025,558,21)
text('ORIGINIUM IMPLEMENTATION INTO LIVING CREATURES',0,0,555.8,14.9,identifier,0,locus,'Roman',tracking=-.2)
for f,x in [(6893,1054),(6897,1047),(6903,1033),(6909,1027),(6921,1025)]:shift(locus,f,x,558.2)
strike=plate('Redaction',-12,3.9,1,5.9,'000000',1,locus)
for f,x in [(6923,0),(6924,36),(6925,126),(6926,272),(6927,456),(6928,550),(6929,581)]:size(strike,f,x,1,1)
lab=glass('ffffff',exposure([(6945,0),(6946,26),(6947,61),(6948,100),(6950,193),(6952,255)]),'Lab label')
identifier2=text('LAB-1',392,553,104,25.5,lab,22,None,'Tag')
dx,dy=identifier2.location.x-392,-identifier2.location.y
for f,x in [(6945,420),(6948,404),(6952,394),(6955,392)]:shift(identifier2,f,x+dx,dy)
for f0,f1,sz,outline in [(6913,6918,8,0),(6921,6928,10,1.3),(6931,7016,7.6,0)]:
 target=border('Target',233-sz/2,559-sz/2,sz,sz,'ffffff',outline,22) if outline else tile('Target',233,559,sz,sz,white,22)
 show(target,(f0,f1))
probe=group('Pointer',0,371.6,24)
probe.rotation_euler.z=radians(-30)
beam=plate('Measurement',-32,-1.2,680,2.4,'cecece',0,probe)
tip=tile('Point',0,0,6.4,6.4,'ffffff',1,probe)
tip.rotation_euler.z=radians(30)
for f,x in [(6908,0),(6909,79),(6910,165),(6911,244),(6912,314),(6913,355),(6914,395),(6916,448),(6918,494),(6921,537),(6924,562),(6927,571.5),(6930,572)]:
 length=x/cos(radians(30))
 size(beam,f,(length+32)/680,1,1);shift(tip,f,length,0)
visibility(probe,(6909,7016))
letterbox(162,163)
# Separate optical paths in compositor so the detector stencil isn't
# dragged through the same point-spread function as the slide.
tvl=s.view_layers[0];tvl.name='Specimen'
ovl=s.view_layers.new('Reticle')
for name in (scale_name,dust_name):tvl.layer_collection.children[name].exclude=True
ovl.layer_collection.children[tissue_name].exclude=True
s.use_nodes=True
tree=s.node_tree;tree.nodes.clear()
def comp(kind,x,y):
 n=tree.nodes.new('CompositorNode'+kind);n.location=(x,y);return n
def collect(layer,x,y):
 n=comp('RLayers',x,y);n.layer=layer.name;return n.outputs['Image']
field=collect(tvl,-700,320)
ink=collect(ovl,-700,-60)
def focal(q,x,y,pts):
 n=comp('Blur',x,y);n.filter_type='GAUSS'
 for f,d in pts:key(n.inputs['Size'],'default_value',f,(d,d))
 tree.links.new(q,n.inputs[0])
 return n.outputs[0]
blur=focal(field,-380,320,[(6886,50),(6889,38),(6896,16),(6905,23),(6912,14),(6926,13),(6937,12),(6944,12),(6950,13),(6962,19),(6977,17),(6982,22),(6992,21),(7006,23),(7016,23)])
etch=focal(ink,-380,-60,[(6886,10),(6896,.62),(6904,6),(6911,.54)])
add=comp('AlphaOver',10,120)
tree.links.new(blur,add.inputs[1]);tree.links.new(etch,add.inputs[2])
tree.links.new(add.outputs[0],comp('Composite',350,120).inputs[0])
r.image_settings.color_mode='RGB'
