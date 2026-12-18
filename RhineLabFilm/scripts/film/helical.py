"""One master cartridge and two independent rotations.
The stock rotates once per 250 frames. The wrapped cross section is
half-periodic. Each measured axis is stored as a position on the final
film gate, a tangent, a twist, its inclination and two half-dimensions.
"""
station=read('film/helix.json')
members=len(station)
radial_stock={}
def spin_angle(u,f):
 j=int(round(u*members))%members
 lean=-59+29*smooth(f,5349,5363)-8*smooth(f,5364,5374)+40*smooth(f,5375,5384)-2*smooth(f,5384,5399)
 return station[j][3]-(f-5410)*360/250+crane[max(5342,min(f,5416))][7]+lean*smooth(j,54,73)*(1-smooth(j,105,123))
def solved_frame(j):
 x,y,ta,phase,slope,w,h=station[j]
 z=-107*sin(tau*j/members)
 theta=radians(ta)
 k=(6470-z)/6470
 # The cap catches the measuring light slightly in front of the centre.
 offset=1.45*sqrt(1-slope*slope)
 p=Vector(((x-960-offset*cos(theta))*k,(540-y+offset*sin(theta))*k,z))
 view=(Vector((0,0,6470))-p).normalized()
 normal=Vector((sin(theta),cos(theta),0.))
 normal=(normal-view*normal.dot(view)).normalized()
 tangent=normal.cross(view)*sqrt(1-slope*slope)+view*slope
 axis=Matrix((normal,tangent.cross(normal),tangent)).transposed().to_quaternion()
 return p,axis,normal,Vector((w*k/48.4,h*k/34.55,.925*k))
run('film/rail.py')
def orient_stock(j):
 u=j/members
 p,q1,n1,dims=stopped[j]
 a=obj('Film %03d'%j,None,None,p);a.rotation_mode='QUATERNION'
 a.empty_display_size=3
 sleeve=group('Cartridge • %03d'%j,p=a)
 swing(sleeve,a,j)
 sleeve.instance_type='COLLECTION';sleeve.instance_collection=lips
 p,q0,dims=bearing(j,5342)
 start=5315 if 88<=j<=122 else 5347 if 17<=j<=66 else 5342
 surface=oxide_body.copy()
 C.objects.link(surface)
 surface.parent=sleeve
 surface.name='Amber shell / %03d'%j
 roll_key(surface,u,n1,start>5345)
 show(surface,(start,5965))
 hardware=5365 if start>5345 else start
 show(sleeve,(hardware,5965))
 radial_stock[j]=(a,p,q0,q1,u)
 detail0=group('Docket • %03d'%j,p=sleeve)
 detail0.instance_type='COLLECTION';detail0.instance_collection=detail;show(detail0,(hardware,5965))
 etch=group('Print • %03d'%j,p=sleeve)
 etch.rotation_euler.z=pi
 etch.instance_type='COLLECTION';etch.instance_collection=printed;show(etch,(hardware,5371))
 for f in [5175,5966]:rot(sleeve,f,0,0,spin_angle(u,f))
for j in range(members):orient_stock(j)
