"""A fan travelling past the lens. Guides describe the nickel corners.
Racks are rigid stock instances, with two orthogonal axes determined in
the local tangent frame of each sight line. The rear curve continues behind.
"""
section('03b    Foreground / tangent to the binding')
# Five knots along the shelf: horizontal, vertical, depth, edge direction.
# The fan passes very close to the optical centre, hence the irregular steps.
fan=[
 [5175,     1120,-190,510,159,  1371,-31,376,151,  1597,85,266,139,  1981,317,166,130, 2559,804,105,119],
 [5193,     956,-155,470,164,  1174,-29,319,151,  1432,126,203,144,  1960,468,136,136, 2919,1054,87,111],
 [5201,     718,-103,427,179,   933,31,300,168,   1210,172,183,157,  1758,453,113,139, 2744,914,68,121],
 [5206,     482,-85,389,187,    692,21,259,174,   1039,239,164,158,  1621,601,103,138, 2807,1174,67,111],
 [5211,     397,-131,395,208,   601,12,272,201,    842,291,181,184,  1363,708,104,149, 2595,1164,66,93],
 [5215,     368,-96,403,217,    528,54,292,204,    781,372,183,192,  1408,778,111,174, 2620,1162,64,130],
 [5219,     110,-82,381,201,    255,109,269,192,   580,414,196,177,  1358,704,107,161, 2758,932,59,106],
 [5222,    -168,-60,369,198,    -46,157,261,186,   365,408,171,166,  1278,709,89,143, 2997,949,53,83],
 [5225,    -532,-12,351,198,   -377,145,228,183,   156,382,138,161,  1013,643,74,134, 3010,908,42,79],
 [5227,    -880,47,317,190,    -621,211,190,175,  -182,398,111,158,   601,612,59,134, 2849,1017,34,83],
 [5229,   -1465,182,281,184,  -1208,243,159,169,  -843,423,87,155,    -15,688,45,133, 1759,1430,29,88],
 [5231,   -1530,387,255,179,  -1386,549,138,166, -1137,739,77,155,   -530,1154,41,133,  890,2337,26,89],
 [5234,   -1600,596,249,178,  -1522,918,132,165, -1330,1311,72,154,  -810,1895,39,132,  690,3326,24,92]]
# This is the second visible edge of each jacket. Following both ends of
# the binding prevents the close cards from extending off the left margin.
tails=[
 [5175, 1165,1030,904,801,1040],
 [5193, 922,819,761,729,744],
 [5200, 802,701,627,553,495],
 [5205, 683,557,453,421,490],
 [5208, 482,328,212,124,60],
 [5211, 337,302,97,37,81],
 [5213, 256,326,375,458,556],
 [5215, 250,257,241,295,362],
 [5217, 60,-115,-330,-740,-1100],
 [5221, -620,-855,-1210,-1900,-2880]]
section('01b    Folding guides / raised tabs')
tabs=C
tabcoat=glass('d7c6ae',.92)
for z0 in [-1.967,1.967]:
 block('Binding keeper',-41.4,-34.2,7.5,4.65,.436,tabcoat,z0,None,.174)
 tile('Press here',-40.86,-33.56,6.,.249,'ede7dd',z0*1.142)
 for j in range(12):tile('Contacts',-34.+j*1.02,-9.,.546,2.9,'f7efdd',z0)
 head=sphere('Guide pin',(-45.,31.31,z0),1.13,pins,u=16,v=12);head.scale.z=.37
s.collection.children.unlink(tabs)
section('03b    Foreground / binding rail')
casts=[]
for f,_,_,optic,sx,sy in camposes[:60]:
 guide=[[j,*[spline(fan,f,4*j+k+1) for k in range(4)]] for j in range(5)]
 xend=[[j,spline(tails,f,j+1)] for j in range(5)]
 casts.append((f,guide,xend,optic*1920/36,960-sx*1920,540+sy*1920))
for j in range(27):
 o=group('Approach / %02d'%j,p=cam);o.rotation_mode='QUATERNION'
 o.instance_type='COLLECTION';o.instance_collection=prototype
 o.scale=(.354,.354,.419)
 detail0=group('Nickel and contacts / %02d'%j,p=o)
 detail0.instance_type='COLLECTION';detail0.instance_collection=detail
 keeper=group('Guide / %02d'%j,p=o)
 keeper.instance_type='COLLECTION';keeper.instance_collection=tabs
 show(o,(5176,5233))
 show(detail0,(5217,5233))
 show(keeper,(5176,5233))
 past=None
 for f,guide,xend,opt,cx,cy in casts:
  a=j/6.5
  x,y,d,direction=(spline(guide,a,k) for k in range(1,5))
  d*=1.174
  pt=Vector(((x-cx)*d/opt,(cy-y)*d/opt,-d))
  eye=pt.normalized()
  theta=radians(direction)
  tangent=Vector((cos(theta),-sin(theta),0))
  tangent=(tangent-eye*tangent.dot(eye)).normalized()
  bend=radians(-5-21*smooth(f,5216,5227)+9*smooth(a,2.55,4))
  depth=radians(54+19*smooth(f,5213,5223)+7*smooth(a,1.5,3.5))
  if f<=5219:
   gap=x-spline(xend,a,1)
   # A ray through the other end of the case intersects a sphere of
   # constant radius, centred on the first visible corner.
   front=max(gap,123.)
   yy=-sin(theta)*front/max(.25,-cos(theta))
   ray=Vector(((x-front-cx)/opt,(cy-y+yy)/opt,-1)).normalized()
   mid=pt.dot(ray)
   off=pt.length_squared-mid*mid
   if off>96.79**2:
    pt*=96.79/sqrt(off)
    mid=pt.dot(ray)
    off=96.79**2
   endpoint=ray*(mid+sqrt(max(.0,96.8**2-off)))
   target=(endpoint-pt).normalized()
   bend=lerp(min(1.3,math.asin(min(.999,max(-.999,target.dot(eye))))),bend,smooth(f,5215.6,5219))
   depth=radians(lerp(-13+8*smooth(f,5211,5215),62,smooth(f,5215,5220)))
  X=cos(bend)*tangent+sin(bend)*eye
  Y=tangent.cross(eye)*cos(depth)+(eye*cos(bend)-tangent*sin(bend))*sin(depth)
  orient=Matrix((-X,-Y,X.cross(Y))).transposed().to_quaternion()
  if past and orient.dot(past)<0:orient.negate()
  past=orient.copy()
  key(o,'rotation_quaternion',f,orient)
  key(o,'location',f,.354*(pt+X*48.4+Y*34.55))
run('film/shelf.py')
