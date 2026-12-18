"""The approach and the release use the same gimbal as the stopped view.
The moving rail is keyed at source cadence. One row controls all bearings.
"""
crane={f:q for f,*q in read('film/crane.json')}
def carriage(q):
 yaw,elev,bank,width,zoom,x,y,angle,depth,rake,toe,k,banking=q
 return Vector((sin(radians(yaw))*cos(radians(elev)),sin(radians(elev)),cos(radians(yaw))*cos(radians(elev))))*(width*zoom/36)
# Seen over the rack, different parts of the crossover pass through a
# grazing angle at different instants. Interpolate the normal component
# along the path before easing into the stationary bearings.
def gate_cosine(j,f,base):
 def band(left,mid,nose,knot,tip):
  shoulder=lerp(left,mid,smooth(j,76,91))
  arm=lerp(shoulder,nose,smooth(j,91,100))
  throat=lerp(arm,knot,smooth(j,100,111))
  return lerp(throat,tip,smooth(j,111,125))
 rows=[(5342,.30,.37,.51,.43,.46),(5351,.153,.227,.316,.31,.38),
       (5358,.079,.153,.306,.32,.33),(5365,.035,.057,.269,.302,.36),
       (5372,.144,.284,.38,.358,.331),(5378,.289,.413,.531,.237,.245),
       (5385,.56,.612,.563,.012,.151),(5390,.51,.67,.64,.022,.142),
       (5395,.61,.729,.748,.098,.174),(5402,.7,.78,.79,.493,.516)]
 r=next(i for i,row in enumerate(rows[1:],1) if f<=row[0] or i==len(rows)-1)
 x,y=rows[r-1:r+1]
 near=lerp(band(*x[1:]),band(*y[1:]),ramp(f,x[0],y[0]))
 return lerp(base,near,smooth(j,56,75)*(1-smooth(j,125,138))*(1-smooth(f,5393,5403)))
def orbit_basis(j,p,q,eye,f):
 angle,depth,rake,toe,k,banking=q[7:]
 x,y,ta,phase,slope,w,h=station[j]
 ray=(eye-p).normalized()
 # Pitch is measured in the optical plane, not against the world axes.
 before=stopped[j-1][0].copy();after=stopped[(j+1)%members][0].copy()
 span=after-before;span.z*=depth
 N=ray.cross(span).normalized()
 T=N.cross(ray).normalized()
 phase0=radians(toe)
 normal=N*cos(phase0)+T*sin(phase0)
 horizontal=T*cos(phase0)-N*sin(phase0)
 amp=.5+.5*math.tanh((j-92)/7.55)
 r0=max(-.967,min(.967,slope*rake+banking*(amp-.4)))
 r0=gate_cosine(j,f,r0)
 tangent=horizontal*sqrt(1-r0*r0)+ray*r0
 return Matrix((normal,tangent.cross(normal),tangent)).transposed().to_quaternion()
def bearing(j,f):
 p,end,n,dims=stopped[j]
 q=crane[max(5342,min(f,5416))]
 p=p.copy();p.z*=q[8]
 pitch=min(.994,station[j][4]*q[9])
 # The right arm is seen edge on a fraction later than the hinge.
 if 5378<f<5415:
  sweep=smooth(j,100,112)*(1-smooth(j,138,145))
  pitch*=1.-.662*sweep*smooth(f,5378,5392)*(1-smooth(f,5399,5415))
 view=(Vector((0,0,6470))-p).normalized()
 t=n.cross(view).normalized()*sqrt(1-pitch**2)+view*pitch
 hold=Matrix((n,t.cross(n),t)).transposed().to_quaternion()
 if f<5406:
  move=orbit_basis(j,p,q,carriage(q),f)
  ori=move.slerp(hold,smooth(f,5386,5406))
 else:ori=hold
 if ori.dot(end)<0:ori.negate()
 return p,ori,Vector((dims.x*q[11],dims.y*q[11],dims.z))
def swing(sleeve,a,j):
 prev=None
 for f in crane:
  pos,rotation,scale=bearing(j,f)
  if prev and prev.dot(rotation)<0:rotation.negate()
  prev=rotation.copy()
  key(a,'rotation_quaternion',f,rotation)
  key(a,'location',f,pos)
  key(sleeve,'scale',f,scale)
  rot(sleeve,f,0,0,spin_angle(j/members,f))
stopped=[solved_frame(j) for j in range(members)]
