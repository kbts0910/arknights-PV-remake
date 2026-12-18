"""A camera travelling on tangent frames, then pulling back to the front orthogonal axis."""
cam.data.sensor_fit='HORIZONTAL'
def basis_view(target,view,right,up,width,dist,x,y):
 rot=Matrix((right,up,view)).transposed().to_quaternion()
 return (target+view*dist,rot,dist*36/width,(960-x)/1920,(y-540)/1920)
def railway(u,angle,pitch,bank,width,x,y,zoom):
 p,T,N,H=basis(u)
 phi=radians(pitch);tau0=radians(angle);bank=radians(bank)
 V=(T*sin(tau0)+(N*cos(phi)+H*sin(phi))*cos(tau0)).normalized()
 X=(T-V*V.dot(T)).normalized();Y=V.cross(X)
 return basis_view(p,V,X*cos(bank)-Y*sin(bank),Y*cos(bank)+X*sin(bank),width,width*zoom/36,x,y)
def portraitview(yaw,elev,bank,width,d,x,y,center=(0,0,0)):
 V=Vector((sin(radians(yaw))*cos(radians(elev)),sin(radians(elev)),cos(radians(yaw))*cos(radians(elev))))
 X=Vector((0,1,0)).cross(V).normalized();Y=V.cross(X).normalized()
 a=radians(bank)
 return basis_view(Vector(center),V,X*cos(a)+Y*sin(a),Y*cos(a)-X*sin(a),width,d,x,y)
# path parameter, angle toward tangent, normal rotation, tangent on screen,
# projected width, principal point and lens.
shots=[
 [5175, 0.506, -39, 137, 170, 421, 350, -218, 42],
 [5203, 0.544, -26, 151, 175, 453, 532, -114, 41],
 [5213, 0.565, -23, 167, 175, 441, 354, 105, 40],
 [5222, 0.572, -24, 172, 173, 438, 359, 156, 39],
 [5230, 0.576, -23, 171, 173, 427, 335, 182, 39],
 [5238, 0.584, -25, 169, 175, 374, 254, 165, 39],
 [5246, 0.599, -32, 166, 182, 305, 254, 113, 38],
 [5253, 0.611, -35, 161, 192, 246, 410, 102, 37],
 [5261, 0.629, -31, 152, 202, 202, 748, 115, 37],
 [5268, 0.653, -24, 145, 202, 183, 986, 74, 36],
 [5277, 0.679, -16, 126, 179, 174, 1071, -84, 35],
 [5284, 0.694, -16, 108, 160, 155, 955, -228, 34],
 [5289, 0.7, -15, 106, 157, 134, 628, -295, 33],
 [5299, 0.707, -14, 105, 158, 107, 412, -156, 33],
 [5310, 0.711, -1, 106, 161, 88, 655, 455, 33],
 [5318, 0.723, -18, 94, 148, 136, 790, 963, 34],
 [5323, 0.73, -26, 82, 116, 180, 759, 904, 35],
 [5330, 0.733, -34, 76, 91, 205, 782, 776, 37],
 [5335, 0.73, -34, 76, 81, 216, 851, 738, 38],
 [5342, 0.712, -27, 78, 71, 239, 939, 666, 39],
 [5348, 0.695, -19, 82, 59, 264, 974, 595, 40],
 [5357, 0.673, -9, 93, 43, 303, 851, 506, 40],
 [5366, 0.64, 2, 102, 39, 338, 809, 372, 39],
 [5375, 0.61, -2, 103, 34, 400, 682, 296, 37]]
def spline(points,f,slot):
 i=next((j for j in range(1,len(points)) if points[j][0]>=f),len(points)-1)
 a,x,y,z=(points[max(0,min(len(points)-1,i+j))] for j in [-2,-1,0,1])
 dt=y[0]-x[0];t=ramp(f,x[0],y[0])
 h0=(y[slot]-a[slot])*dt/(y[0]-a[0])
 h1=(z[slot]-x[slot])*dt/(z[0]-x[0])
 return lerp(x[slot],y[slot],smooth(t))+h0*t*(1-t)**2+h1*t*t*(t-1)
camposes=[]
def boom(q):
 yaw,elev,bank,width,zoom,x,y=q[:7]
 return portraitview(yaw,elev,bank,width,width*zoom/36,x,y)
for frame in range(5175,5342):
 pose=railway(*[spline(shots,frame,i) for i in range(1,9)])
 if frame>5326:
  ease=smooth(frame,5326,5342)
  # Align the old tangent rail with the crane before it takes the load.
  q=[v+(frame-5342)*(w-v)/4 for v,w in zip(crane[5342],crane[5346])]
  match=boom(q)
  pose=(pose[0].lerp(match[0],ease),pose[1].slerp(match[1],ease),*[lerp(a0,b0,ease) for a0,b0 in zip(pose[2:],match[2:])])
 camposes.append((frame,*pose))
camposes.extend((f,*boom(q)) for f,q in crane.items())
camposes.append((5966,*boom(crane[5416])))
last=None
for f,loc,orient,optic,sx,sy in camposes:
 if last and orient.dot(last)<0:orient.negate()
 last=orient.copy()
 key(cam,'location',f,loc);key(cam,'rotation_quaternion',f,orient);key(cam.data,'lens',f,optic)
 key(cam.data,'shift_x',f,sx);key(cam.data,'shift_y',f,sy)
for f,k in [(5176,.348),(5207,.212),(5214,.086),(5224,.062),(5228,.029),(5231,.025),(5235,.195),(5243,.237),(5286,.079),(5290,.024),(5297,.015),(5304,.036),(5308,.149),(5312,.127),(5341,.153),(5379,.202),(5398,.327),(5406,.228)]:key(r,'motion_blur_shutter',f,k)
# Continuous studio cyclorama behind the moving camera. Screen-space shading
# keeps the warm centre fixed throughout the macro move.
haze('eeeae6')
wt=s.world.node_tree
n=wt.nodes.new('ShaderNodeTexCoord');n.location=(-700,100)
env=image(wt,'film/surfaces/porcelain.png',n.outputs['Window'],-440,100)
wire(wt,env.outputs[0],wt.nodes['Background'].inputs[0])
run('film/approach.py')
