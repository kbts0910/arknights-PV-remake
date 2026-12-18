"""Shot helpers. Layout units are source pixels, origin at the upper left, +Z toward the eye."""
import bmesh
tau=2*pi
def tag(f,name):s.timeline_markers.new(name,frame=f)
def haze(c):
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=col(c)
def clear():
 r.film_transparent=True;r.image_settings.color_mode='RGBA'
def shutter(t=.32):
 r.use_motion_blur=True;r.motion_blur_position='CENTER';r.motion_blur_shutter=t
def lens(x=960,y=540,d=4500,w=1920):
 cam.data.type='PERSP';cam.data.lens=d*36/w;cam.location=x,-y,d
def look(eye,target,up='Y'):
 cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z',up).to_euler()
def section(name):
 global C
 C=collection(name)
def shift(o,f,x,y,z=None):
 key(o,'location',f,(x,-y,o.location.z if z is None else z))
def size(o,f,q,v=None,t=None):
 key(o,'scale',f,(q,q if v is None else v,q if t is None else t))
def rot(o,f,x=0,y=0,z=0):
 key(o,'rotation_euler',f,(radians(x),radians(y),radians(z)))
def group(name,x=0,y=0,z=0,p=None):
 a=obj(name,None,p,(x,-y,z));a.empty_display_size=15;return a
swatches={}
def paint(c):
 if type(c)!=str:return c
 if c not in swatches:swatches[c]=flat('Ink #'+c,c)
 return swatches[c]
def lighting(m,t,opacity):
 # Analytic emission plus transmitted colour. Avoid a stochastic coverage
 # test on the large sheet plastics. Unlit surfaces do not scatter rays.
 e=t.nodes.get('Emission');out=t.nodes.get('Material Output')
 e.location=(850,180);wire(t,opacity,e.inputs[1])
 trans=node(t,'BsdfTransparent',850,-120)
 wire(t,mathnode(t,'SUBTRACT',1,opacity,590,-320,True),trans.inputs[0])
 both=node(t,'AddShader',1100,60);out.location=(1320,60)
 wire(t,trans.outputs[0],both.inputs[0]);wire(t,e.outputs[0],both.inputs[1]);wire(t,both.outputs[0],out.inputs[0])
def variable(t,pts,label,x=-540,y=-420):
 if isinstance(pts,(list,tuple)):
  v=value(t,label,x,y)
  for f,q in pts:key(v,'default_value',f,q)
  return v
 return pts
def glass(c,a,name='Opacity'):
 m,t,out=shader(name,c)
 lighting(m,t,variable(t,a,'Coverage'));return m
def mixlist(t,q,stops,x=90,y=180,mode='LINEAR'):
 ramp=node(t,'ValToRGB',x,y);d=ramp.color_ramp;d.interpolation=mode
 while len(d.elements)>1:d.elements.remove(d.elements[-1])
 for i,(at,c) in enumerate(stops):
  elem=d.elements.new(at) if i else d.elements[0];elem.position=at
  elem.color=col(c) if isinstance(c,str) else (float(c),)*3+(1,)
 wire(t,q,ramp.inputs[0]);return ramp.outputs[0]
def gradient(name,stops,axis=1,opacity=1):
 m,t,out=shader(name,stops[0][1])
 xyz=node(t,'TexCoord',-1130,80).outputs['Generated'];fac=sep(t,xyz,axis,-800,100)
 wire(t,mixlist(t,fac,stops),out)
 if opacity!=1:lighting(m,t,variable(t,opacity,'Coverage'))
 return m
def tex(name,path,opaque=True,amount=1,uv=False,extend='EXTEND'):
 m,t,out=shader(name,'ece6de');v=node(t,'TexCoord',-1050,150).outputs['UV' if uv else 'Generated']
 n=image(t,'film/'+path,v,-690,150);n.extension=extend;wire(t,n.outputs[0],out)
 a=variable(t,amount,'Strength')
 if not opaque:a=n.outputs[1] if amount==1 else mathnode(t,'MULTIPLY',a,n.outputs[1],-70,-250)
 if not opaque or amount!=1:lighting(m,t,a)
 return m
def plate(name,x,y,w,h,c,z=0,p=None):
 return mesh(name,[(0,0,0),(0,-h,0),(w,-h,0),(w,0,0)],[(0,1,2,3)],paint(c),p,(x,-y,z))
def tile(name,x,y,w,h,c,z=0,p=None):
 return rect(name,p,x+960,y+540,w,h,paint(c),z)
def poly(name,pts,c,z=0,p=None):
 return mesh(name,[(x,-y,*([u[0]] if u else [0])) for x,y,*u in pts],[list(reversed(range(len(pts))))],paint(c),p,(0,0,z))
def stroke(name,pts,c,width=1,z=0,p=None,closed=False):
 if len(pts)==2 and len(pts[0])==2:
  (x,y),(xx,yy)=pts;o=tile(name,(x+xx)/2,(y+yy)/2,hypot(xx-x,yy-y),width,c,z,p);o.rotation_euler.z=-atan2(yy-y,xx-x);return o
 return strokes(name,[pts],c,width,z,p,closed)
def strokes(name,lines,c,width=1,z=0,p=None,closed=False,detail=1):
 cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=width*.5;cu.bevel_resolution=detail;cu.use_fill_caps=True
 for pts in lines:
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
  sp.points.foreach_set('co',[a for x,y,*v in pts for a in (x,-y,v[0] if v else 0,1)])
  sp.use_cyclic_u=closed
 return obj(name,cu,p,(0,0,z),paint(c))
def fill(name,polygons,c,z=0,p=None):
 cu=b.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.resolution_u=1;cu.fill_mode='BOTH'
 for pts in polygons:
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
  sp.points.foreach_set('co',[a for x,y in pts for a in (x,-y,0,1)])
  sp.use_cyclic_u=True
 return obj(name,cu,p,(0,0,z),paint(c))
def disc(name,x,y,rad,c,z=0,p=None,aspect=1,segments=80):
 pts=[(rad*cos(i*tau/segments),rad*aspect*sin(i*tau/segments),0) for i in range(segments)]
 return mesh(name,pts,[list(range(segments))],paint(c),p,(x,-y,z))
def orbit(name,x,y,rad,c,width=1,z=0,p=None,aspect=1,start=0,end=360,n=160):
 o=stroke(name,[(rad*cos(radians(lerp(start,end,i/n))),rad*aspect*sin(radians(lerp(start,end,i/n)))) for i in range(n+1)],c,width,z,p)
 o.location.x=x;o.location.y=-y;return o
def border(name,x,y,w,h,c,width=1,z=0,p=None):
 return stroke(name,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,width,z,p,True)
def block(name,x,y,w,h,depth,c,z=0,p=None,bevel=0,segments=3):
 vs=[(i*w/2,j*h/2,k*depth/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 fs=[[3,2,1,0],[4,5,6,7]]+[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)]
 o=mesh(name,vs,fs,paint(c),p,(x,-y,z))
 if bevel:
  be=o.modifiers.new('Edge polish','BEVEL');be.width=bevel;be.segments=segments;be.harden_normals=True
 return o
def spin_mesh(name,profile,c,p=None,loc=(0,0,0),n=96,loop=True,smooth=True):
 # Radius, height in object coordinates. Profiles turn about the Z axis.
 vs=[(rad*cos(j*tau/n),rad*sin(j*tau/n),height) for rad,height,*_ in profile for j in range(n)]
 fs=[]
 for i in range(len(profile)-int(not loop)):
  a=i*n;d=(i+1)%len(profile)*n
  fs.extend([(a+j,a+(j+1)%n,d+(j+1)%n,d+j) for j in range(n)])
 o=mesh(name,vs,fs,paint(c[0] if isinstance(c,list) else c),p,loc)
 if isinstance(c,list):
  for m in c[1:]:o.data.materials.append(paint(m))
 for q in o.data.polygons:
  q.use_smooth=smooth
  if len(profile[q.index//n])>2:q.material_index=profile[q.index//n][2]
 return o
def sphere(name,loc,radius,c,p=None,u=40,v=26):
 me=b.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=radius)
 bm.to_mesh(me);bm.free()
 for face in me.polygons:face.use_smooth=True
 return obj(name,me,p,loc,paint(c))
def duplicate(template,name,p,loc):
 o=obj(name,template.data,p,loc);o.scale=template.scale;o.rotation_euler=template.rotation_euler;return o
def text(txt,x,y,w,h,c='101211',z=1,p=None,font='Medium',at=None,tracking=0,shear=0):
 o=typeset(txt,font,paint(c),shear=shear,animated=at is not None)
 place(o,p,x,-y,z,w,h,tracking)
 if at is not None:
  if isinstance(at,tuple):
   a,b=at;typewriter(o,lambda i:round(lerp(a,b,i/max(len(txt)-1,1))))
  elif isinstance(at,list):typewriter(o,lambda i:at[min(i,len(at)-1)])
  else:typewriter(o,at)
 return o
def logo(name,cx,cy,w,c,z=1,p=None,thick=26.5):
 q=group(name,cx,cy,z,p);k=w/310
 # The top branch has a narrow square cut just above the crossover.
 path=V['contour']
 stroke(name+' / contour',[(x-155,y-71.5) for x,y in path[127:]+path[1:111]],c,thick,0,q)
 for x in (-85,85):tile('Polarity',x,0,48,15,c,1,q)
 tile('Polarity',-85,0,15,48,c,1.5,q)
 q.scale=(k,k,k);return q
def layers(p):
 # Traverse a complete hierarchy only at construction time.
 return [p,*p.children_recursive]
def visibility(p,*intervals):
 for o in layers(p):
  if o.type!='EMPTY':show(o,*intervals)
def letterbox(top=162,bottom=150,p=None,z=200):
 plate('Top matte',-2,-2,1924,top+2,'000000',z,p)
 plate('Bottom matte',-2,1080-bottom,1924,bottom+2,'000000',z,p)
def center_axes(o,x,y,z=0):
 # Shift a mesh origin without changing the apparent position.
 d=Vector((x,-y,z));o.data.transform(Matrix.Translation(-d));o.location+=d
def add_tag(obj,keyname,helptext):
 obj[keyname]=helptext
 return obj
