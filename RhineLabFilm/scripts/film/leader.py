"""Three-dimensional acetate ribbon with polished rails and a lower return.
The two long curves are independent. Heights change fastest around the drive.
"""
section('07    S-wrap & tension wires')
def rail_path(path,n=112):
 # Centripetal Catmull-Rom, sampled by approximate arc length.
 v=[Vector(q) for q in path]
 dist=[0.]
 for x,y in zip(v,v[1:]):dist.append(dist[-1]+(y-x).length)
 ext=[2*v[0]-v[1]]+v+[2*v[-1]-v[-2]]
 result=[];i=0
 for j in range(n+1):
  u=dist[-1]*j/n
  while i+2<len(v) and u>dist[i+1]:i+=1
  t=(u-dist[i])/(dist[i+1]-dist[i])
  a,b0,c,d=ext[i:i+4]
  alpha,beta,gamma=[(r1-r0).length**.5 for r0,r1 in ((a,b0),(b0,c),(c,d))]
  v1=beta*((b0-a)/alpha-(c-a)/(alpha+beta)+(c-b0)/beta)
  v2=beta*((c-b0)/beta-(d-b0)/(beta+gamma)+(d-c)/gamma)
  result.append(b0+(c-b0)*t*t*(3-2*t)+v1*t*(1-t)**2-v2*t*t*(1-t))
 return result
def sweep_ribbon(name,p,a,b0,mt,edge_mat,line,thick=6.4):
 ns=len(a);vs=[];fs=[]
 for l0,l1 in zip(a,b0):
  for v,h in ((l0,0),(l1,0),(l1,thick),(l0,thick)):vs.append((v.x,-v.y,v.z-h))
 for side in range(4):
  for j in range(0,4*(ns-1),4):fs.append((j+side,j+(side+1)%4,j+4+(side+1)%4,j+4+side))
 o=mesh(name,vs,fs,mt,p);o.data.materials.append(edge_mat)
 for face in o.data.polygons:
  face.material_index=(face.index//(ns-1))%2
  face.use_smooth=True
 for path in (a,b0):stroke(name+' / polished edge',[tuple(q) for q in path],line,1.56,p=p)
 return o
outside=[(83.66,355.7,149.3),(145.1,362.49,139.36),(210.64,353.61,133.64),(278.4,331.75,129.51),(347.46,295.28,126.42),(413.71,242.34,123.19),(466.19,175.03,119.24),(496.6,92.69,116.25),(501.15,15.71,114.26),(489.1,-55.39,111.67),(473.01,-124.15,108.82),(468,-195.78,103.53),(470.7,-224,100.8)]
inside=[(199.9,297.3,149.26),(249.18,282.54,139.98),(311.72,251.99,131.44),(369.79,207.55,124.28),(415.69,149.37,119.63),(441.06,83.5,117.31),(444.2,14.74,115.54),(432.11,-52.62,113.36),(416.14,-119.02,109.87),(402.99,-193.9,103.14),(403.7,-224.0,98.71)]
out_back=[(329.1,163.3,101.3),(391.9,142.5,102.5),(443.9,99.1,102.6),(479.7,45.2,102.4),(494.8,-12.7,101.1),(489.1,-81.5,98.5),(465.9,-150.1,97.4)]
in_back=[(344.8,105.3,103.7),(389.6,75.7,103.6),(421.7,35.2,100.5),(435.5,-15.9,93.5),(426.9,-83.5,88.2),(410.7,-148.2,92.3)]
ribbon=graded('Ribbon / cast','b7ada7','3e393c',exposure(.116,.427))
edging=graded('Ribbon / side','ada59e','403c3d',exposure(.27,.656))
rim2=graded('Ribbon / edge','645a54','faf6f4',exposure(.676,.917))
backing=graded('Ribbon / matte','b2a7a0','645a5b',exposure(.161,.18))
sweep_ribbon('Leader / capstan',wheel,rail_path(outside),rail_path(inside),ribbon,edging,rim2,6.74)
sweep_ribbon('Leader / return',wheel,rail_path(out_back),rail_path(in_back),backing,edging,haze_mat,7.74)

# The outgoing wire is tangent to the crown of the drive. The other
# runs all the way to its bottom. Both are seated on the inclined follower.
twine=graded('Tension cord / binder','736866','584e53',exposure(.835,.799))
shine=graded('Tension cord / steel','fcfcf9','fffefe',exposure(.482,.898))
def cord(pts,p=wheel):
 stroke('Tension cord',pts,twine,2.35,p=p)
 stroke('Tension cord / highlight',[(x,y,z+1.19) for x,y,z in pts],shine,1.26,p=p)
cord([(-64,-318.72,151.35),(578.74,-426.53,78.4)])
cord([(172.63,326.06,-6.28),(732.07,-5.98,108.5)])
def cable_arc(parent,start,end,r0,r1,z0,z1):
 path=[]
 for j in range(205):
  k=j/204
  r=lerp(r0,r1,k)
  a=radians(lerp(start,end,k))
  path.append((r*cos(a),r*sin(a),lerp(z0,z1,k)))
 cord(path,parent)
# Two non-coplanar loops. In front view the paths separate at the
# crown. At 1115 the lower one already passes under the tilted flange.
def winding(pts):
 cord([tuple(q) for q in rail_path(pts,265)])
winding([(578.74,-426.53,78.4),(625.83,-430.28,75.64),(664.2,-424.92,75.31),(701.32,-413.33,75.15),
 (736.29,-395.47,74.58),(768.4,-372.07,72.42),(796.69,-344.76,67.24),(819.57,-314.77,58.69),
 (835.7,-282.05,47.82),(843.25,-245.67,36.35),(841.18,-206.12,27.11),(832.01,-165.5,22.06),
 (818.75,-125.8,20.65),(800.9,-88.92,22.48),(777.82,-55.4,22.8),(723.7,-18,23.8),
 (651,5.11,24.7),(574.8,.21,24.7),(504.3,-30,27.1),(442.8,-77.3,28.9),(402.5,-144.7,29.3),
 (387,-223.6,26.8),(404.76,-309.77,14.26),(449.05,-377.4,21.45),(514.79,-426.74,23.47),
 (592.74,-450.54,20.41),(673.46,-446.89,19.98),(750.41,-418.91,24.05),(811.28,-361.52,23.57),
 (845.43,-288.3,19.74),(849.93,-210.46,21.21),(824.57,-136.99,22.1),(787.7,-74,49.32),(732.07,-5.98,108.5)])
winding([(389.24,-218.14,78.61),(395.74,-257.39,81.71),(408.45,-294.79,83.53),(427.23,-329.32,83.6),
 (451.55,-359.68,83.14),(480.86,-385.45,82.54),(514.06,-406.3,80.97),(549.85,-421.16,78.5),(587.36,-429.08,76.42)])
cable_arc(primary,60,119,352.28,364,-6.18,5.58)
cable_arc(primary,120.2,261,365.34,348.6,7.4,149.53)
# Folded stock. Its first two creases are high on the wall. The base rail
# drops below the guide as it enters the curved section of the supply.
section('08    Amber leader')
rail0=[Vector(p) for p in [(-219.1,313.1,135.7),(-125.5,381.2,120.8)]]
rail0+=rail_path([(-47.5,402.6,72.3),(-9.82,405.9,72.1),(50.18,402.61,71.9),(120,388.56,71.72),(189.45,359.71,71.5),(249.3,318.7,71.1),(294.52,267.1,70.53),(336.68,185.51,69.9),(357.21,96.26,69.74),(347.49,2.83,72.83)])
def extrude_leader():
 vs=[];fs=[];mt=[]
 for j,v in enumerate(rail0):
  norm=Vector((v.x+6.64,v.y-22.96,0)).normalized()
  seat=v-norm*16.7
  for probe in (v,seat,seat-Vector((0,0,14.9)),v-Vector((0,0,14.9))):
   vs.append((probe.x,-probe.y,probe.z))
  if j>0:
   for k in range(4):
    fs.append((4*j+k-4,4*j+(k+1)%4-4,4*j+(k+1)%4,4*j+k))
    mt.append(0 if k in (0,3) else 1)
 fs.extend(((0,1,2,3),(len(vs)-1,len(vs)-2,len(vs)-3,len(vs)-4)));mt.extend((1,1))
 o=mesh('Supply / stock',vs,fs,leader,wheel)
 o.data.materials.append(graded('Amber / undercut','9e632e','7c3405'))
 for face,k in zip(o.data.polygons,mt):face.material_index=k
 glints=graded('Amber / lit edge','e9cbae','ffae71',exposure(.12,.55))
 for dz,w in [(.5,1.31),(-9.8,1.97)]:
  stroke('Supply / edge glint',[(p.x,p.y,p.z+dz) for p in rail0],glints,w,p=wheel)
  stroke('Supply / seam',[(p.x,p.y,p.z+dz-2.12) for p in rail0],leader_edge,1.73,p=wheel)
extrude_leader()
