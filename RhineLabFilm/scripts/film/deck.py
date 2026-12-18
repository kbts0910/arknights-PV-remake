"""Indexed case fan. The same linked jacket mesh and type travel through a staggered rotation."""
section('12a    Jacket / editable master')
artwork=C
is_intro=scene_name=='kristen'
template=group('Local envelope')
polymer=tex('Frosted laminate','surfaces/laminate.png',False)
# Broad ceiling bank at the head of the rail. Its reflection tracks the
# true local X direction of each linked cover instead of a time envelope.
def lamplight(mat):
 t=mat.node_tree
 lamp=node(t,'VectorTransform',-1660,1015)
 lamp.vector_type='VECTOR';lamp.convert_from='OBJECT';lamp.convert_to='WORLD'
 lamp.inputs[0].default_value=(1,0,0)
 unit=node(t,'VectorMath',-1415,1007);unit.operation='NORMALIZE'
 wire(t,lamp.outputs[0],unit.inputs[0])
 projected=sep(t,unit.outputs[0],1,-1150,1017)
 facing=mixlist(t,projected,[(0,.89),(.116,.82),(.4,.5),(.76,.123),(.9,.005)],-901,1002)
 eye=sep(t,node(t,'TexCoord',-1645,613).outputs['Window'],0,-1411,593)
 meter=mixlist(t,eye,[(0,.608),(.138,.602),(.185,.476),(.221,.135),(.273,.014),(.376,.005)],-904,506)
 # Smaller, flatter highlights on the founder's larger fan.
 if is_intro:
    meter=mixlist(t,eye,[(0,.23),(.12,.185),(.22,.151),(.32,.07),(.389,0)],-911,335)
    facing=mathnode(t,'ADD',mathnode(t,'MULTIPLY',facing,.63,-583,1004),.36,-376,916)
 k=mathnode(t,'MULTIPLY',facing,meter,-258,718)
 e=t.nodes.get('Emission')
 surface=e.inputs[0].links[0].from_socket
 polished=mix(t,k,surface,col('fffffa'),93,689)
 if not is_intro:
    # Polished shoulders and the shadow of the bound edge. The highlights
    # follow the local lid and pass behind each of the adjacent jackets.
    coords=node(t,'TexCoord',-1624,1756).outputs['Generated']
    ix=sep(t,coords,0,-1410,1528)
    iy=sep(t,coords,1,-1396,2000)
    along=mixlist(t,ix,[(0,.934),(.018,.788),(.027,.387),(.044,.182),(.059,.02),(.084,0),(.14,.001),(.18,.021),(.229,0),(.759,0),(.962,.44),(.992,.836),(1,.945)],-1014,1576)
    cap=mixlist(t,iy,[(0,.76),(.037,.403),(.149,.051),(.298,0),(.724,0),(.933,.062),(.966,.191),(.993,.892)],-1028,2011)
    edge=mathnode(t,'MAXIMUM',along,cap,-526,1776)
    polished=mix(t,edge,polished,col('fffefa'),339,1342)
 wire(t,polished,e.inputs[0])
lamplight(polymer)
# Fully parented 3D masters. Type is shared across every linked instance.
block('Jacket • body',0,0,187,129,5.16,'d2cbbc',-3,template,1.8)
block('Jacket • clear surround',0,0,217.6,155,6,glass('e4ddc7',.045),-3,template,2)
tile('Jacket • opal lid',0,0,217,155,polymer,.2,template)
border('Hairline',-107,-76,214,152,glass('fffffd',.875),1.37,1,template)
barcolor=glass('eae5d9',.52)
tile('Lower rail',-2,78,209,3,barcolor,0,template)
tile('Cap',3,-79,210,4,glass('c3bcaf',.27),-2,template)
tile('Notch',-97,-72,18,9,'d9d3c9',3,template)
for x,y in [(103,-71),(-102,71)]:
 disc('Nickel',x,y,4,'bbb7ad' if is_intro or x>0 else 'f1ede6',2,template,segments=16)
 disc('Fastener',x,y,2.45,'797565' if is_intro or x>0 else 'dfded8',3,template,segments=12)
border('Bond line',-101,-71,202,142,glass('ffffff',.762),.6,1.2,template)
border('Bond line',-97,-67,194,134,glass('f1eee4',.41),.51,1.3,template)
tile('White stock',-86.4,-39.5,13.12,42,'e7e5dc' if is_intro else 'f2eff0',1,template)
q=group('Binding',-84.2,-57,2,template);q.rotation_euler.z=-pi/2
text('RHINE LAB.LLC.',0,0,25,3,'585151',1,q,'Medium')
text('NO.001',0,6,14.8,4.6,'565258',1,q,'Label')
logo('Stock mark',-1.2 if is_intro else -12.31,-6.55 if is_intro else -7.9,105.8,'ffffff',3,template)
text('RHINE·LAB',-44,26,89,5.1,'ffffff',3,template,'Bold',tracking=5.55)
# A single, editable glass jacket, instanced by every support on the rail.
for detail_object in artwork.objects:detail_object.cycles.use_motion_blur=False
s.collection.children.unlink(artwork)
section('12    Indexed carrier / ripple')
run('film/conveyor.py')
