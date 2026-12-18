"""Read the evaluated Blender geometry, including collection instances.

Each view uses the same triangles. Small print, studio cards, mattes and
the optical grade are selectively stripped for clarity. No screen capture.
"""
import re
from zlib import crc32
from math import sqrt
import numpy as np
from layout import PROFILES,PORTRAITS
SHORT=re.compile(r'\.\d{3}$')
def clean(name):return SHORT.sub('',name)
def palette(k,f,n,col,mat,kind,rgb,flat):
    """Return diffuse value, shader family and which view to omit."""
    if n.startswith(('Top matte','Bottom matte','Side matte')):return
    if k=='visit':
        if n in ('Background','Start flash','Wipe','Well • back wall') or col.startswith('08 '):return
        if f>=673 and col[:2] in ('04','07'):return
        if f<673:
            return (.84 if n in ('Inside','Gate A','Gate B') else .154,4,0)
        if n.startswith('Lane '):return (.845,0,0)
        if n.startswith(('Frost •','Carrier / die','Frosted sleeve','Shutters / bevel')):return
    if k in ('reels','transfer','visit'):
        if n in ('Reference field','Working area','Grid / perimeter','Grid / projection',
               'Base / polished datum','Base / lower baffle','Carrier / die line',
               'Top matte','Bottom matte','Sync loss','Vermilion','Sliding shutter'):return
        if 'Incident overlay' in col or 'Window / internal reflection' in col:return
        if n.startswith(('Drive / optical window','Shutter','Return / meniscus','Stray light','Specular line',
                          'Drive / suspended flange','Lettering film')):return
        if n.startswith(('Tension cord','Leader / capstan','Leader / return','Drive / leader')):return (.964,3,0)
        if 'amber' in (n+mat).lower() or 'feed stock' in mat.lower():return (.538,0,0)
        if 'hole' in n.lower() or 'inner' in n.lower():return (.51,0,0)
        return (.82+.084*rgb,0,0)
    if k=='bound':
        if n.startswith(('Interior score','Rolled lip','Recess','Polished stud','Nickel seat',
                         'Contacts','Ruling','Near seam','Seam','Guide pin','Stud','Binding keeper',
                         'Press here','Pull tab','Adhesive','Docket','Indicator')):return
        if n.startswith(('Optical case','Amber shell','Guides in depth','Refractive jacket')):
            return (.889 if not n.startswith('Guides') else .651,0,0)
        if 'Legend' in col:return (.232 if rgb<.5 else .86,1,1)
        return
    if k=='corridor':
        if n.startswith(('Glare','Reflected','Opposite light wall','End / light','Landing reflection',
                         'Inside passage light','Long reflection','Ground','Stretched glass','Distant jamb')):return
        return (.597+.36*rgb,0,1 if n.startswith(('Front canopy','Service soffit','Side wall','Second reveal','Louvre')) else 0)
    if k in ('preface','outro','emblem','warning','interface'):
        if n in ('Background','Opaque at 5965','Tube glow','Off','Fade','Sweep','Graticule'):return
        if k=='interface' and n in ('Folder','Tab','Classified','Selected','Redacted'):return (.695,1,0)
        if k=='interface' and n in ('Meter','Completed','Pointer','Current address','Trace','Index'):return (.36,3,0)
        if k=='outro' and n=='Nameplate':return (.16,1,0)
        if k=='outro' and n=='ARKNIGHTS':return (.995,1,0)
        if k=='warning' and n=='Outline':return (.775,1,0)
        return (.14,4,0)
    if k=='directory':
        if n in ('Oscilloscope','Square pitch / lines','Glimmer','Halo','Milk','Gesso'):return
        if n.startswith(('Company watermark','Polarity')):return (.782,1,0)
        if '04 ' in col or kind=='FONT':return (.173,1,0)
        if n=='Archive paper':return (.874,1,0)
    if k in PROFILES:
        if n in ('Specimen iris','Focus','Mirror of the filament','Water on glass','Field','Radial light','Etching','Etching • glass','Cast shadow','Diffuse contact',
                  'Diffuse scanner','Print head / common gate','Projection • backing','Security threads'):return
        if mat.startswith('Print / ') and k in PORTRAITS:return (.85,2,0)
        if n=='Wright / restricted':return (.217,4,0)
        if n=='Microfiche / negative print':return (.234,1,0)
        if kind=='FONT':return (.096+.747*rgb,1,0)
        if n.startswith(('Atom','Orbital','Bond','Pylon','Tower','Foil','Relief /','Fission','Loop','Helix')):
            if 'shadow' in n.lower():return
            return (.758+.157*rgb,0,0)
        if n.startswith(('Keyline','Notch','Divider','Tick','Register','Reference','Hairline','Pin contact','Punch')):
            return (.378,1,0)
        if n.startswith(('Label','Live','Next','Segment','Cue','Bullet','Acid green')):return (.302,3,0)
        if n in ('Card','Recess','Backing') and mat.startswith('Opacity') and rgb>.51:return (.808+rgb*.08,1,0)
    if k=='infusion':
        if n in ('Sweep','Backlight','Opal sheet','Polished ivory','Softbox / return','Left window'):return
        if n.startswith('HAYDN'):return
        return (.72 if 'Stopper' in n or 'Cap' in n else .906,0,0)
    if k=='pills':
        if 'Bright studio' in col or n.startswith(('Ground','Jar •','Capsule •','Dash','INVESTED')):return
        if n=='Capsule':return (.922,0,0)
        if n in ('Amber moulding','Safety rim','Closure','Screw cap / grip','Screw bead','Uncoated paper'):
            return (.706 if 'Amber' in n else .926,0,0)
    if k=='cells':
        if n in ('Scratches','Black carrier'):return
        if n=='Field diaphragm':return (.714,0,0)
        return (.379,0,0)
    if k=='ink':
        if col[:2] in ('01','07','08'):return
        return (.355+.58*rgb,0,0)
    if k=='incident':
        if n in ('Paper','Wet drag','Wet drag II','Drag II','Dust','Print through','Delamination','Office shadow',
                 'Light leak','Dissolved','Through mark','Abrasion','Aperture'):return
    return (.138+.804*rgb,1 if kind=='FONT' or flat else 0,0)

def vertices(o,kind):
    converted=o.type!='MESH'
    m=o.to_mesh() if converted else o.data
    if m is None:return
    try:
        nv=len(m.vertices);nt=len(m.loop_triangles)
        if not nt or not nv:return
        v=np.empty((nv,3),'f');n=np.empty((nv,3),'f')
        idx=np.empty((nt,3),'i')
        m.vertices.foreach_get('co',v.ravel())
        m.vertices.foreach_get('normal',n.ravel())
        m.loop_triangles.foreach_get('vertices',idx.ravel())
        uv=np.zeros((nv,2),'f')
        if kind==2:
            layer=m.uv_layers.active
            if layer:
                ln=len(m.loops)
                tc=np.empty((ln,2),'f');ii=np.empty(ln,'i')
                layer.data.foreach_get('uv',tc.ravel());m.loops.foreach_get('vertex_index',ii)
                uv[ii]=tc
            else:
                uv=(v[:,:2]-np.min(v[:,:2],0))/np.maximum(np.ptp(v[:,:2],0),1e-7)
        return np.hstack((v,n,uv)).astype('f',copy=False),idx
    finally:
        if converted:o.to_mesh_clear()

class Body:
    def __init__(self,ctx,prog,data):
        pts,faces=data
        self.vbo=ctx.buffer(pts)
        self.ibo=ctx.buffer(faces)
        self.vao=ctx.vertex_array(prog,[(self.vbo,'3f 3f 2f','position','normal','textureUV')],self.ibo)
        self.tris=len(faces)
    def close(self):
        self.vao.release();self.vbo.release();self.ibo.release()
def is_moving(data,o):
    return bool(data.animation_data or o.modifiers or getattr(data,'shape_keys',None))
def obj_collection(o):
    return next((x.name for x in o.users_collection),'')

class Library:
    def __init__(self,ctx,prog,name):
        self.ctx=ctx;self.prog=prog;self.k=name
        self.cache={};self.moving=[];self.info={}
    def close(self):
        for mesh in self.cache.values():
            if mesh:mesh.close()
        self.cache={};self.moving=[];self.info={}
    def clear_moving(self):
        for key in self.moving:
            if self.cache[key]:self.cache[key].close()
            del self.cache[key]
        self.moving=[]
    def gather(self,dg,f):
        self.clear_moving()
        out=[];total=0
        unique=set()
        for instance in dg.object_instances:
            o=instance.object
            if o.type not in ('MESH','CURVE','FONT','SURFACE','META') or o.hide_render:continue
            if instance.is_instance and instance.parent.hide_render:continue
            # Curve objects also yield a mesh under their own name in
            # recent dependency graphs. Keep just the evaluated curve.
            if o.type=='MESH' and o.original.type!='MESH':continue
            if o.data is None:continue
            name=o.name
            if self.k=='bound' and name.startswith(('Nickel','Recess','Polished','Rolled','Interior','Contacts','Guide pin','Stud','Press here','Seam','Near seam')):continue
            key=o.original.as_pointer()
            if key not in self.info:
                mat=o.active_material
                rgb=sqrt(max(0,min(1,mat.diffuse_color[1]))) if mat else .782
                self.info[key]=(obj_collection(o.original),clean(mat.name) if mat else '',rgb,
                                is_moving(o.original.data,o.original),o.original.data.as_pointer())
            col,mat,rgb,dynamic,ptr=self.info[key]
            if self.k in PROFILES:
                if o.parent and o.parent.name.startswith('Security fibre'):continue
                if clean(name)=='Card' and mat=='Opacity' and rgb<.711:continue
            item=palette(self.k,f,clean(name),col,mat,o.type,rgb,o.type=='MESH' and len(o.data.vertices)<=5)
            if not item:continue
            colour,mode,exclude=item
            # A camera layer may use the same mesh for several names.
            # Live fonts and shape-keyed meshes need per-frame evaluation.
            tablekey=(ptr,key if dynamic else 0,mode==2)
            if tablekey not in self.cache:
                raw=vertices(o,mode)
                self.cache[tablekey]=Body(self.ctx,self.prog,raw) if raw else None
                if dynamic:self.moving.append(tablekey)
            geo=self.cache[tablekey]
            if not geo:continue
            mat4=np.asarray(instance.matrix_world,dtype='f')
            if (abs(mat4[:3,:3]).max()<1.e-9):continue
            mark=(name,mat4.tobytes())
            if mark in unique:continue
            unique.add(mark)
            tag=(crc32((name+(instance.parent.name if instance.is_instance else '')).encode())%127+1)/128.
            out.append((geo,mat4.T.copy().tobytes(),(colour,mode,tag,0.),exclude))
            total+=geo.tris
        return out,total
