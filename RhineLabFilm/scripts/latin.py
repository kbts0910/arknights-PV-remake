"""Per-run Latin typography. The JSON records font, scales, baseline and
optical centers measured in local screen pixels, never raster images."""
latin_layout=read('latin.json')
def latin_centres(o,indices):
 b.context.view_layer.update()
 me=o.to_mesh()
 try:
  xs={i:[] for i in indices}
  for f in me.polygons:
   xs[f.material_index].extend(me.vertices[j].co.x for j in f.vertices)
  return [(min(xs[i])+max(xs[i]))*.5 for i in indices]
 finally:o.to_mesh_clear()

def tune_latin(o,k,text,spacing):
 name='brand' if k=='brand' else text
 if name not in latin_layout:return
 weight,sx,sy,baseline,*targets=latin_layout[name]
 inds=[i for i,c in enumerate(text) if not c.isspace()]
 if len(inds)!=len(targets):return
 weight={'WELCOME TO':'Display','RHINE LAB.LLC.':'Reverse','RHINE LAB':'Corner'}.get(name,weight)
 d=o.data;d.font=faces[weight];d.resolution_u=12
 d.space_character=1+2*spacing/sx
 # Measure with one slot per character. The disposable probe is also
 # used for unanimated text, leaving its original single material intact.
 p=d.copy()
 p.materials.clear()
 for i,fmt in enumerate(p.body_format):
  p.materials.append(black);fmt.material_index=i
 tmp=obj('Kerning probe',p)
 try:
  base=latin_centres(tmp,inds)
  for i in inds:p.body_format[i].kerning=10
  moved=latin_centres(tmp,inds)
  # Blender kerning is relative to the preceding glyph advance.
  for j,i in enumerate(inds[:-1]):
   response=(moved[j+1]-moved[j])-(base[j+1]-base[j])
   gain=(targets[j+1]-targets[j])/sx-(base[j+1]-base[j])
   d.body_format[i].kerning=p.body_format[i].kerning=10*gain/response
  p.body_format[inds[-1]].kerning=0
  start=latin_centres(tmp,inds)[0]
 finally:
  b.data.objects.remove(tmp,do_unlink=True)
  b.data.curves.remove(p)
 o.scale=(sx,sy,1)
 o.location=(targets[0]-960-start*sx,540-baseline,o.location.z)
