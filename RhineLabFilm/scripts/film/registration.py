"""Calibrated finder timing and two coalescing traces.
Each trace is a thin resin-plane mesh, reprojected from its two end marks.
The four blinking squares, including their final pulse, have separate keys.
"""
def register_traces():
 track={int(f):q for f,q in read('film/registration.json').items()}
 finders=[b.data.objects['Finder %d'%i] for i in range(4)]
 lines=[b.data.objects[n] for n in ('Lower trace','Upper trace')]
 # The contraction runs all the way down to a short black dash.
 b.data.objects.remove(pt,do_unlink=True)
 for o in lines+finders:
  o.animation_data_clear()
  for at in (854,980):
   for p in ('hide_render','hide_viewport'):key(o,p,at,True)
 for f,(ends,points) in track.items():
  yaw,e,sc,x,y,dist=poses[str(f)]
  eye=carriage_eye(f)
  R=Matrix.Rotation(-radians(yaw),3,'Z')@Matrix.Rotation(radians(90-e),3,'X')
  depth=sample(f,[(857,-.073),(960,-.073),(965,-.084),(969,-.305)])
  def local(u,v):
   ray=R@Vector((u-960,540-v,-sc*dist))
   return eye+ray*((depth-eye.y)/ray.y)
  intervals=[(local(x0,y0),local(x1,y1)) for x0,y0,x1,y1 in ends]
  if len(intervals)==1:
   a,z=intervals[0];mid=a.lerp(z,.5)
   intervals=[(a,mid),(mid,z)]
  for i,mark in enumerate(finders):
   visible=bool(points and points[i])
   for p in ('hide_render','hide_viewport'):key(mark,p,f,not visible)
   if visible:
    key(mark,'location',f,local(*points[i]))
    key(mark,'scale',f,(1.083,1,.9))
  for i,line in enumerate(lines):
   for p in ('hide_render','hide_viewport'):key(line,p,f,not intervals)
   if not intervals:continue
   a,z=intervals[i];delta=z-a
   w=(line.data.vertices[1].co-line.data.vertices[0].co).length
   key(line,'location',f,(a+z)*.5)
   key(line,'rotation_euler',f,(0,-math.atan2(delta.z,delta.x),0))
   key(line,'scale',f,(max(.00001,delta.length/w),1,sample(f,[(857,1.211),(919,1.177),(945,1.148),(951,1.212),(961,1.353),(966,1.244),(972,1.157),(975,1.039),(978,.741)])))
register_traces()
