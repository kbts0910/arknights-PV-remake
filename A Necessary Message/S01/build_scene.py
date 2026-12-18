"""Blender 5.3. Build portable, editable multiplane shots from scene.json.

Run blender.exe -b --factory-startup --python-exit-code 1 -P build_scene.py
Optional arguments after -- are input directory and a test render frame.
Positive X to the right, negative Y down, world origin at image centre.
One Blender unit is 100 pixels. Plane origin is the top left of the image.
"""
import json, math
from pathlib import Path
import sys
import bpy

args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent
config = root / "full.json"
if not config.exists(): config = root / "scene.json"
data = json.loads(config.read_text(encoding="utf-8-sig"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "S01 · Snowfield"
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 12
sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = False
sc.cycles.use_animated_seed = False
sc.cycles.max_bounces = 0
sc.cycles.transparent_max_bounces = max(24, len(data["layers"])+3)
sc.cycles.pixel_filter_type = 'BOX'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100
sc.render.fps, sc.render.fps_base = 25, 1.0
sc.render.film_transparent = False
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.filepath = "//renders/S01_"
sc.render.dither_intensity = 0
sc.view_settings.view_transform = 'Raw'
sc.view_settings.look = 'None'
sc.world = bpy.data.worlds.new("No ambient light")
sc.world.color = (0, 0, 0)
sc.frame_start = 0
sc.frame_end = int(data["end"])
bpy.context.preferences.filepaths.save_version = 0

def group(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c

rig = group("00 · Camera and matte")
art = group("01 · Artwork")
camdata = bpy.data.cameras.new("Ortho · 100 px per unit")
camdata.type = 'ORTHO'
camdata.ortho_scale = 19.2
camdata.clip_end = 500
camdata.passepartout_alpha = 1
cam = bpy.data.objects.new("Camera · 1920 × 1080", camdata)
cam.location = (0, 0, 50)
rig.objects.link(cam)
sc.camera = cam

def plane(name, w, h, where, z):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(0,0,0), (0,-h/100,0), (w/100,-h/100,0), (w/100,0,0)], [], [(0,1,2,3)])
    uv = mesh.uv_layers.new(name="Image UV")
    for loop, xy in zip(uv.data, [(0,1),(0,0),(1,0),(1,1)]):
        loop.uv = xy
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    ob.location.z = z
    where.objects.link(ob)
    return ob

def material(name):
    mat = bpy.data.materials.new(name)
    if not mat.use_nodes:
        mat.use_nodes = True
    mat.node_tree.nodes.clear()
    return mat, mat.node_tree.nodes, mat.node_tree.links.new

black, nodes, wire = material("Black · optical matte")
out = nodes.new("ShaderNodeOutputMaterial")
out.location = (250,0)
em = nodes.new("ShaderNodeEmission")
em.inputs[0].default_value = (0,0,0,1)
wire(em.outputs[0], out.inputs[0])
black.diffuse_color = (0,0,0,1)
for name,y,h,z in [("Black backing",0,1080,-12),("Top matte",0,256,12),("Bottom matte",816,264,12)]:
    ob = plane(name,1920,h,rig,z)
    ob.location.xy = (-9.6,(540-y)/100)
    ob.data.materials.append(black)
    ob.hide_select = True

def layer_material(name,img):
    mat, nodes, link = material(name)
    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (670, 100)
    tex = nodes.new("ShaderNodeTexImage")
    tex.location = (-680, 150)
    tex.image = img
    tex.interpolation = 'Linear'
    tex.extension = 'CLIP'
    op = nodes.new("ShaderNodeValue")
    op.name = op.label = "Opacity"
    op.location = (-370,-180)
    mul = nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY'
    mul.location = (-120,-155)
    link(tex.outputs['Alpha'],mul.inputs[0])
    link(op.outputs[0],mul.inputs[1])
    em = nodes.new("ShaderNodeEmission")
    em.location = (120,115)
    link(tex.outputs['Color'],em.inputs[0])
    clear = nodes.new("ShaderNodeBsdfTransparent")
    clear.location = (120,275)
    mix = nodes.new("ShaderNodeMixShader")
    mix.location = (400,230)
    link(mul.outputs[0],mix.inputs[0])
    link(clear.outputs[0],mix.inputs[1])
    link(em.outputs[0],mix.inputs[2])
    link(mix.outputs[0],out.inputs[0])
    nodes.active = tex
    return mat, op.outputs[0]

def linear(idblock):
    anim = idblock.animation_data
    if anim is None or not anim.action: return
    for layer in anim.action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(anim.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:
                        key.interpolation = 'LINEAR'

def wind_mesh(ob, img, pose):
    # A 20 px lattice keeps the collar pinned and separates the ribbon and hem.
    t,dx,dy,curl,lower,tip,wind,hair = pose
    w,h = img.size
    nx,ny = 75,29
    verts, deformed, faces = [],[],[]
    unit = lambda v: max(0., min(1.,v))
    for j in range(ny):
        for i in range(nx):
            u,v = i*w/(nx-1), j*h/(ny-1)
            verts.append((u/100,-v/100,0))
            x,y = u,v
            for _ in range(4):
                left = unit((810-x)/475)
                right = unit((x-1055)/150)
                rise = unit(y/230)
                crest = math.sin(x/290 + t*.34)*left
                tx = dx*(1-left)+right*tip*hair*rise+wind*crest*5
                ty = dy*(1-left)+wind*(left*(curl+(lower-curl)*unit((y-228)/140))+crest*5)
                ty += right*hair*tip*.26*rise
                x,y = u+tx*unit(x/150), v+ty*unit(min(y,560-y)/135)
            deformed.append((x/100,-y/100,0))
            k=j*nx+i
            if j<ny-1 and i<nx-1: faces.append((k,k+nx,k+nx+1,k+1))
    mesh = ob.data
    mesh.clear_geometry()
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name='Cloth UV')
    for loop in mesh.loops:
        k=loop.vertex_index
        uv.data[loop.index].uv=((k%nx)/(nx-1),1-(k//nx)/(ny-1))
    ob.shape_key_add(name='Basis',from_mix=False)
    shape = ob.shape_key_add(name='Wind',from_mix=False)
    for point,coord in zip(shape.data,deformed): point.co=coord
    shape.slider_max=2
    shape.value=1

# Screen-space positions of the hips and both heels matched on held poses.
# The controller empties drive the actual painted shoes. The IK armature
# is an unrendered representation of the bones hidden by the blowing snow.
from mathutils import Vector
poses=json.loads((root/'frost/travel/contacts.json').read_text())
pins=group('05 · Reverse angle | hips and foot controls')
whole=bpy.data.objects.new('Walk · all controls',None);pins.objects.link(whole)
whole.empty_display_type='CIRCLE';whole.empty_display_size=.11
whole['Units']='Film frame 224–351. Screen axes. Rig does not print.'
controllers={}
rest={}
def anchor(q,id):
    xx,yy=q[id]; ox,oy=q['offset']
    if id in ('left','right'):yy-=7
    return Vector(((xx+ox-960)/100,(284-yy-oy)/100,0.))
def switch(ob):
    for n,h in [(0,True),(223,True),(224,False),(351,False),(352,True)]:
        ob.hide_viewport=h
        ob.keyframe_insert(data_path='hide_viewport',frame=n,group='Show guides')
switch(whole)
for label,id in [('Pelvis','hip'),('Heel · L','left'),('Heel · R','right')]:
    control=bpy.data.objects.new(label,None)
    pins.objects.link(control)
    control.show_in_front=True;control.empty_display_type='CIRCLE'
    control.empty_display_size=.053 if id=='hip' else .034
    control.parent=whole
    for row in poses:
        point=anchor(row,id)
        rest[row['n'],id]=point
        control.location=point
        for n in (row['n'],row['end']-1):
            control.keyframe_insert(data_path='location',frame=n,group='Footfall')
    switch(control)
    linear(control)
    controllers[id]=control
# Armature has a neutral slight bend at the knee. Assign both feet
# independent 2-link IK destinations without any stretching.
skeleton=bpy.data.armatures.new('Leg mechanism · two-bone IK')
obj=bpy.data.objects.new('Under the coat · IK',skeleton);pins.objects.link(obj)
obj.hide_render=True;obj.show_in_front=True;skeleton.display_type='STICK'
bpy.context.view_layer.objects.active=obj;obj.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,start,end,parent=None):
    b=skeleton.edit_bones.new(name)
    b.head=start;b.tail=end
    if parent:b.parent=parent
    return b
rootbone=bone('Root',(0,0,0),(0,.26,0))
for side,offset in [('L',-.038),('R',.038)]:
    thigh=bone('Thigh.'+side,(offset,0.,0.),(offset+.105,-.378,.068),rootbone)
    shin=bone('Shin.'+side,(offset+.105,-.378,.068),(offset,-.76,0.),thigh)
    shin.use_connect=True
bpy.ops.object.mode_set(mode='OBJECT')
pelvis=obj.pose.bones['Root'].constraints.new('COPY_LOCATION')
pelvis.target=controllers['hip']
for side,target in [('L','left'),('R','right')]:
    b=obj.pose.bones['Shin.'+side]
    ik=b.constraints.new('IK');ik.target=controllers[target]
    ik.chain_count=2;ik.use_stretch=False
    b.ik_stretch=0.;obj.pose.bones['Thigh.'+side].ik_stretch=0.
switch(obj)
obj.select_set(False)
bpy.context.view_layer.objects.active=None
def pin(ob,layer):
    px,py=layer.get('hinge',[0.,0.])
    if 'hinge' not in layer:return 0.,0.
    for v in ob.data.vertices:
        v.co.x-=px/100;v.co.y+=py/100
    name=layer['name']
    label=name.split('_')[1]
    joint={'LeftStep':'left','RightStep':'right'}.get(label,'hip')
    ob['Pivot']=label
    if label in ('Scumble','Powder'):
        return px/100,-py/100
    ob.parent=controllers[joint]
    where=rest[layer['phase'],joint]
    return px/100-where.x,-py/100-where.y

bins = {}
def subcollection(layer):
    k=layer['name'].split('_')[0]
    label={'G00':'03a · Glaze paper','G01':'03a · Glaze paper','G02':'03b · First folds','G03':'03b · First folds','G04':'03b · First folds','G05':'03c · Boot ink','G06':'03c · Boot ink','G07':'03c · Boot ink','G08':'03d · Passing wind','G09':'03e · Vermilion','G10':'03f · Paper grit','B11':'02f · Hips and heels','B10':'02e · Wood and steel','B09':'02d · Branch strokes','A07':'01e · Primer','A08':'01f · Moving ridge','A09':'01g · Light scatter','M00':'01h · Flash','M01':'01h · Flash','M02':'01h · Flash','M03':'01h · Flash','D09':'04f · Sleeve and train','D10':'04g · Shoulder wind','D11':'04h · Binding','D12':'04i · Winter branch','D13':'04j · Sky paper','D08':'04e - Independent edge marks','D07':'04d - Sky | independent washes','D05':'04b - Hair | independent exposures','D06':'04c - Dry brush | independent exposures','A01':'01b - Ridge washes','A02':'01c - Hilt and sketched blade','A03':'01d - Trunk and thread','Dry':'02b - Wind strokes','A04':'01a - Uphill | coat and legs','B04':'02a - Crossing | coat and legs'}.get(k)
    if not label:label={'A':'01 - Ridge','B':'02 - Tree and sword','C':'03 - Boots','D':'04 - Cloak','J':'02g · Boot dissolve'}.get(k[0],'05 - Paint and fades')
    if label not in bins:
        bins[label]=bpy.data.collections.new(label)
        art.children.link(bins[label])
    return bins[label]

def animate(layer,depth,idx):
    img = bpy.data.images.load(str(root/layer["file"]), check_existing=True)
    if img.packed_file is None:
        img.alpha_mode = 'STRAIGHT'
        img.colorspace_settings.name = "Non-Color"
        img.pack()
    name = f"{idx:02d} · {layer['name']}"
    ob = plane(name,*img.size,subcollection(layer),depth)
    if "wind" in layer:
        wind_mesh(ob,img,layer["wind"])
    ob['Source'] = layer['file']
    ob['Z order'] = layer['z']
    mat, opacity = layer_material(name,img)
    ob.data.materials.append(mat)
    dx,dy=pin(ob,layer)
    keys = sorted(layer['keys'])
    first, last = keys[0][0], keys[-1][0]
    for n,x,y,s,alpha,*rotation in keys:
        if rotation:
            ob.rotation_euler.z = math.radians(rotation[0])
            ob.keyframe_insert(data_path='rotation_euler',index=2,frame=n,group='Motion')
        ob.location.xy = ((x-960)/100+dx,(540-y)/100+dy)
        ob.scale = (s,s,1)
        ob.keyframe_insert(data_path='location',frame=n,group='Motion')
        ob.keyframe_insert(data_path='scale',frame=n,group='Motion')
        opacity.default_value = alpha
        opacity.keyframe_insert(data_path="default_value",frame=n,group="Fade")
    if first>0 or last<sc.frame_end:
        for n,hidden in [(first-1,True),(first,False),(last+1,True)]:
            ob.hide_render = ob.hide_viewport = hidden
            for path in ["hide_render","hide_viewport"]:
                ob.keyframe_insert(data_path=path,frame=n,group='Visibility')
    linear(ob)
    linear(mat.node_tree)
    ob['In']=int(first);ob['Out']=int(last)
    if hasattr(img,'buffers_free'):img.buffers_free()
    return first

layers = sorted(data['layers'],key=lambda layer: layer['z'])
markers = {0: "Opening"}
for i, layer in enumerate(layers,1):
    n = animate(layer,20*i/(len(layers)+1)-10,i)
    markers.setdefault(n,layer["name"])
    if not i%125:print(i,layer["name"],flush=True)
if data.get("markers"):
    markers = {int(n):label for n,label in data["markers"].items()}
for n,label in sorted(markers.items()):
    sc.timeline_markers.new(f"{n:03d}  {label}",frame=int(n))
sc.timeline_markers.new("End",frame=sc.frame_end)
sc.frame_set(int(data.get("preview",0)))
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.overlay.show_overlays = False
            space.shading.type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Snowfield.blend"),compress=True)
print('Packed',sum(i.packed_file is not None for i in bpy.data.images),'Missing',sum(i.packed_file is None for i in bpy.data.images if i.source=='FILE'),flush=True)
if len(args)>1:
    tests=[int(x) for x in args[1:]]
    unseen=[o for o in sc.objects if 'In' in o and not any(o['In']<=n<=o['Out'] for n in tests)]
    if unseen:
        bpy.data.batch_remove(ids=unseen)
        bpy.data.orphans_purge(do_recursive=True)
    for n in tests:
        sc.frame_set(n)
        sc.render.filepath=str(root/'check.png' if n==487 else root/'review'/f'cycle_{n}.png')
        bpy.ops.render.render(write_still=True)
