"""The close rack is the front 35 members of the same spatial loop.

Coordinates describe five knots, pinned to the visible spines in the dolly.
Sweep the frame of each knot back onto its rest tangent as the view widens.
"""
lift=[
 [5314, 5366,5961,288,-5,27,-25, 2464,3258,176,0,27,-12, 1683,2111,118,21,14,1, 612,1430,97,49,13,19, -629,960,168,46,13,24],
 [5317, 4497,5286,202,27,18,-19, 2893,2514,139,29,16,-6, 1503,1227,109,17,15,7, 407,507,133,35,13,17, -418,128,277,48,11,31],
 [5320, 4036,4564,191,26,24,-16, 2502,2074,136,26,20,-8, 996,866,126,13,21,11, 319,467,220,25,11,20, 94,192,458,43,7,11],
 [5323, 3372,3245,158,7,21,-19, 1983,1548,112,2,19,-4, 798,807,142,2,20,15, 456,429,249,21,7,21, 241,166,471,39,2,12],
 [5327, 2032,2693,131,-2,11,-23, 1249,1408,124,-7,14,2, 671,790,159,-6,10,13, 567,423,262,17,8,23, 433,217,453,36,3,15],
 [5332, 1684,2501,127,-7,8,-23, 925,1391,141,-14,11,-1, 713,737,188,-8,9,13, 716,386,294,1,3,15, 697,227,469,25,-5,13],
 [5336, 1166,2215,133,-16,9,-18, 717,1218,156,-20,13,1, 760,668,207,-13,11,9, 893,353,316,-3,4,11, 863,199,481,15,4,16],
 [5340, 709,2084,162,-18,11,-18, 671,1041,184,-23,19,2, 838,522,219,-19,11,8, 1096,258,310,-13,9,13, 1059,142,471,9,8,13],
 [5344, 609,1697,194,-21,16,-9, 688,883,217,-17,20,5, 1086,319,246,-14,14,11, 1287,87,313,-12,6,17, 1294,-38,414,10,4,21],
 [5348, 561,1328,226,-11,26,9, 844,666,231,-3,19,9, 1252,137,263,16,12,13, 1529,-122,327,21,8,18, 1683,-367,385,22,2,24],
 [5353, 646,997,265,13,35,7, 1022,411,273,30,26,14, 1492,3,283,36,12,12, 1785,-268,303,33,7,17, 2015,-641,387,31,-4,22],
 [5358, 723,774,291,38,37,4, 1118,244,288,49,26,9, 1681,22,303,54,7,15, 2007,-245,321,52,3,27, 2282,-421,382,38,4,31]]
# Remember the branch of each relative quaternion. At the top of the
# rack one bearing passes pi, where repeatedly choosing the shortest
# rotation would reverse the path for a single sample.
guide_arc={};guide_key={}
for f,pos0,viewq,optic,sx,sy in camposes:
 if f<5314 or f>5351:continue
 knots=[[i,*[rail(f,lift,1+i*6+n) for n in range(6)]] for i in range(5)]
 w=smooth(f,5339,5350)
 for j in range(88,123):
  anchor,rest,front,_,u=radial_stock[j]
  rest,front,_=bearing(j,f)
  idx=(j-94)/7
  x,y,d,dir0,elev,twist=(spline(knots,idx,n) for n in range(1,7))
  if j<94:y+=(94-j)*132
  close=smooth(f,5314,5323)*(1-smooth(f,5334,5346))
  x-=close*(169.-169.*smooth(j,110,122))
  y+=close*29+smooth(f,5317,5321)*(1-smooth(f,5321,5325))*73
  d*=1.-.107*close
  twist+=13*close
  dir0-=smooth(f,5316,5320)*(1-smooth(f,5322,5326))*19
  dir0-=smooth(f,5322,5327)*(1-smooth(f,5327,5331))*5.4
  elev-=smooth(f,5319,5325)*(1-smooth(f,5337,5344))*16
  twist-=smooth(f,5328,5338)*(1-smooth(f,5343,5349))*26
  q=Vector((x-960+sx*1920,540+sy*1920-y,-optic*1920/36))*(d/1920)
  E=q.normalized()
  h0=radians(dir0)
  T=Vector((cos(h0),-sin(h0),0));T=(T-E*T.dot(E)).normalized()
  elev=radians(elev);twist=radians(twist)
  Y=T*cos(elev)+E*sin(elev)
  X=-(E*cos(elev)-T*sin(elev))*cos(twist)+T.cross(E)*sin(twist)
  r0=viewq@Matrix((X,Y,X.cross(Y))).transposed().to_quaternion()
  target=r0@Quaternion((0,0,1),-radians(spin_angle(u,f)))
  delta=target.inverted()@front
  sign=delta.dot(guide_arc[j]) if j in guide_arc else delta.w
  if sign<0:delta.negate()
  if f>=5339:guide_arc[j]=delta.copy()
  aim=target@Quaternion(delta.axis,delta.angle*w)
  # Key the same hemisphere as the first unblended pose.
  if j in guide_key and aim.dot(guide_key[j])<0:aim.negate()
  guide_key[j]=aim.copy()
  key(anchor,'rotation_quaternion',f,aim)
  key(anchor,'location',f,(pos0+viewq@q).lerp(rest,w))
