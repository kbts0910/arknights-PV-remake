"""Macro shelves. Local tangents determine true rigid frames for the near and
far branches. A separate sight line for each rail keeps the front and rear
spans free of non-uniform scaling through the lens swing.
"""
from bisect import bisect_right
def rail(u,times,index):
 # The rail tracks are sparse. Evaluate only the four knots of the local
 # cubic, even for long optical pulls.
 i=min(len(times)-1,max(1,bisect_right([v[0] for v in times],u)))
 return spline(times[max(0,i-2):i+2],u,index)
handoff={}
def emit_rack(label,anchors,count,distance,primary=96.8,stock=prototype,sub=(),mids=False,step=2):
 section('03    Track / '+label)
 g=group('Dolly • '+label,p=cam)
 g.scale=(distance,)*3
 first=anchors[0][0];last=anchors[-1][0]
 guides_n=(len(anchors[0])-1)//6
 assert all(len(m)==6*guides_n+1 for m in anchors)
 poses=[]
 for f,_,_,optic,sx,sy in camposes:
  if f<first or f>last:continue
  if (f-first)%step!=0 and f!=last and all(row[0]!=f for row in anchors):continue
  knots=[[i,*[rail(f,anchors,1+i*6+j) for j in range(6)]] for i in range(guides_n)]
  poses.append((f,knots,optic*1920/36,960-sx*1920,540+sy*1920))
 for j in range(count):
  mount=group(label+'  /  %02d'%j,p=g)
  mount.rotation_mode='QUATERNION'
  mount.instance_type='COLLECTION';mount.instance_collection=stock
  stop=5280 if label=='Folding shelf' else last
  show(mount,(first,stop))
  for kit in sub:
   if callable(kit):
    kit(j,mount,first,last);continue
   inst=group('Binding hardware',p=mount)
   inst.instance_type='COLLECTION';inst.instance_collection=kit
   show(inst,(first,stop))
  past=None
  for f,knots,opt,cx,cy in poses:
   idx=j*(len(knots)-1)/(count-1)
   x,y,d,direction,angle,tilt=(spline(knots,idx,i) for i in range(1,7))
   if label=='Return':
    near=smooth(f,5313,5322)*(1-smooth(f,5345,5353))
    y+=near*124*(1-smooth(j,18,43))
    d*=1+.193*near
    tilt+=near*6*smooth(j,19,44)
   pt=Vector((x-cx,cy-y,-opt))*(d/1920.)
   eye=pt.normalized()
   w=radians(direction)
   T=Vector((cos(w),-sin(w),0))
   T=(T-eye*T.dot(eye)).normalized()
   a0=radians(angle);b0=radians(tilt)
   U=T*cos(a0)+eye*sin(a0)
   V0=T.cross(eye)*cos(b0)+(eye*cos(a0)-T*sin(a0))*sin(b0)
   X,Y=(U,V0) if primary==96.8 else (V0,U)
   orient=Matrix((-X,-Y,X.cross(Y))).transposed().to_quaternion()
   if past and past.dot(orient)<0:orient.negate()
   past=orient.copy()
   origin=pt if mids else pt+X*48.4+Y*34.55
   if label=='Folding shelf' and 5280<=f<=5288:
    handoff[j-19,f]=(origin*distance,orient.copy())
   key(mount,'location',f,origin)
   key(mount,'rotation_quaternion',f,orient)
# Each knot is an optical position, depth, screen direction and the
# remaining degrees of freedom of the jacket. The pin is at the origin.
section('01c    Counterlight')
counter=C
coat,tt,gate0=shader('Opal • secondary bank','efe6d4')
sight=node(tt,'LayerWeight',-1862,600).outputs['Facing']
edge_color=mixlist(tt,sight,[(0,'ebe2d5'),(.68,'e7d7c5'),(.91,'cbaf94'),(.973,'98796c'),(1.,'56454a')],-1560,560)
local=node(tt,'TexCoord',-1748,-128).outputs['Generated']
side=sep(tt,local,2,-1396,-306)
strip_light=mixlist(tt,side,[(0.,.04),(.06,.5),(.3,.84),(.88,.89),(1.,.08)],-1104,-436)
outward=sep(tt,node(tt,'TexCoord',-1550,1124).outputs['Window'],0,-1174,1057)
flash=mixlist(tt,outward,[(.0,.04),(.37,.0),(.53,.03),(.66,.27),(.82,.93),(.98,.97)],-963,1094)
spark=variable(tt,[(5218,.247),(5225,.58),(5231,.99),(5242,.92),(5252,.45),(5265,.23),(5315,.34),(5329,.09),(5353,.429)],'Crossover',-642,1357)
power=mathnode(tt,'MULTIPLY',flash,spark,-427,968)
rim1=mix(tt,strip_light,edge_color,col('fdf9ee'),-777,430)
pearl=mix(tt,power,rim1,col('f6f2ea'),-339,238)
wire(tt,pearl,gate0)
lighting(coat,tt,variable(tt,[(5201,.154),(5210,.77),(5225,.778),(5236,.708),(5246,.331),(5263,.297),(5271,.585),(5292,.272),(5315,.324),(5331,.624),(5345,.54),(5353,.015)],'Pearlescence'))
block('Guides in depth',0,0,96.8,69.1,3.59,coat,0,None,.625,3)
s.collection.children.unlink(C)
reverse_rail=[
 [5201, 340,-347,613,-120,-32,89, 707,-386,657,-106,-52,89, 1019,-345,696,-96,-58,91, 1207,-427,728,-78,-37,99],
 [5208, 309,254,513,-107,-29,72, 804,288,545,-98,-29,89, 1129,180,629,-98,-39,91, 1229,61,711,-102,-18,99],
 [5213, 138,467,451,-107,-21,79, 707,439,496,-94,-26,84, 1146,365,547,-94,-32,91, 1312,332,600,-88,-15,98],
 [5218, 50,388,451,-109,-33,73, 681,423,456,-91,-26,86, 1156,372,501,-86,-23,93, 1381,334,556,-81,-15,103],
 [5224, -115,338,419,-115,-41,68, 439,394,441,-97,-21,79, 944,405,467,-91,-21,93, 1360,390,498,-81,-31,119],
 [5229, -247,387,357,-111,-28,66, 261,375,417,-99,-24,83, 838,402,468,-98,-18,97, 1303,410,454,-116,-45,131],
 [5234, -679,456,307,-116,-15,65, 126,359,387,-97,-16,83, 631,417,429,-101,-18,97, 1174,485,425,-128,-43,143],
 [5239, -1024,586,225,-114,-19,59, -62,391,337,-104,-23,80, 593,429,384,-109,-28,102, 922,525,344,-136,-44,145],
 [5242, -1218,675,180,-120,-20,43, -548,515,275,-118,-26,62, 96,486,323,-119,-32,102, 412,566,278,-143,-31,132],
 [5245, -2421,894,168,-156,-38,30, -1462,717,206,-135,-25,51, -644,613,278,-121,-27,87, -369,571,271,-125,-54,99],
 [5247, -2835,892,129,-164,-39,43, -2134,773,181,-156,-37,77, -1325,731,203,-143,-42,93, -947,712,246,-149,-27,99]]
emit_rack('Counterturn',reverse_rail,39,.56,stock=counter)
# The second shelf turns out of the far bank, tracks laterally and
# finishes with the opposite binding in view. This makes the gap between
# the two sides of the helix visible as the close shelf rolls.
overhead=[
 [5237, 2477,-1588,92,154,9,147, 2530,-1317,123,148,3,159, 2632,-1149,173,143,6,165, 2740,-954,232,141,11,156],
 [5240, 2122,-1184,76,146,7,143, 1900,-762,92,144,13,143, 1820,-632,120,144,5,143, 1741,-454,153,146,8,143],
 [5243, 1613,-1110,70,148,7,143, 1587,-724,92,149,-1,143, 1451,-316,118,148,-9,143, 1270,-89,148,148,-5,143],
 [5245, 1615,-810,79,158,16,140, 1499,-482,96,158,3,140, 1176,-41,122,158,-16,140, 867,302,164,158,-11,140],
 [5249, 1618,-672,95,173,12,106, 1224,-171,127,173,12,106, 991,314,166,173,12,106, 699,521,193,173,12,106],
 [5252, 1077,-1078,87,179,5,134, 926,-397,104,185,5,134, 831,246,134,187,5,134, 728,622,211,199,5,134],
 [5254, 485,-788,71,204,78,164, 568,-61,86,201,61,161, 633,398,131,198,52,158, 685,659,172,195,40,155],
 [5256, -388,172,96,218,78,187, 121,411,112,215,61,184, 421,562,149,212,52,181, 681,659,167,209,40,178],
 [5259, -498,176,66,228,78,163, 51,449,84,225,61,156, 371,552,113,222,52,155, 736,652,147,219,40,158],
 [5263, -835,-25,46,236,22,145, 14,378,58,223,46,133, 356,556,77,212,50,137, 813,626,103,202,46,138],
 [5266, -704,-91,56,240,11,151, -36,341,60,219,53,148, 391,520,69,213,64,128, 844,616,104,192,66,125],
 [5268, -516,-108,56,239,15,150, 117,291,69,216,52,146, 537,486,73,210,65,126, 889,598,103,192,72,119],
 [5271, -428,-90,66,237,14,153, 148,264,69,217,52,148, 546,382,75,208,73,124, 1001,625,103,185,81,116],
 [5274, -880,-238,66,254,35,150, 154,197,67,235,49,149, 595,328,79,201,77,129, 1414,734,133,190,83,117],
 [5276, -1380,-796,56,171,74,157, -142,-174,66,184,78,153, 920,330,87,199,81,141, 1913,877,147,209,66,139],
 [5278, -2360,-788,68,171,74,162, -664,-25,54,184,78,162, 498,347,79,199,81,158, 1952,874,139,209,66,155],
 [5281, -4089,-910,124,171,74,174, -2098,-352,95,184,78,177, 377,509,69,199,81,177, 1967,907,132,209,66,166],
 [5285, -5815,-904,146,171,74,174, -3938,-315,108,184,78,177, -1102,423,55,199,81,177, 1938,906,92,209,66,166],
 [5291, -8425,-1640,120,171,74,174, -6932,-412,87,184,78,177, -4972,523,52,199,81,177, -3628,983,49,209,66,166]]
emit_rack('Folding shelf',overhead,17,.37,sub=(detail,tabs,),step=1)
# The back crossing. At the closest point it remains visible only through
# the thin slots next to the number stamps.
returning=[
 [5252, -2650,11,372,-122,-12,135, -1821,-21,411,-104,-18,119, -1261,77,472,-87,-8,87, -478,180,503,-77,16,68],
 [5261, -1246,316,405,-117,-19,117, -928,361,405,-105,-18,116, -581,391,446,-87,-11,95, -34,413,472,-79,-2,88],
 [5267, -519,507,452,-119,-34,114, -144,517,455,-96,-18,112, 270,541,478,-93,-18,94, 822,578,507,-82,-15,89],
 [5272, -325,632,456,-116,-44,123, 168,595,461,-102,-22,93, 702,599,462,-86,-17,93, 1623,639,501,-77,-27,82],
 [5278, -221,729,459,-122,-41,114, 314,609,472,-99,-24,104, 975,582,479,-91,-18,95, 1958,674,481,-73,-16,80],
 [5285, -309,912,423,-146,-49,106, 203,749,416,-116,-39,101, 698,638,492,-97,-29,94, 1853,632,572,-86,-19,82],
 [5293, -567,1139,369,-146,-34,107, -52,941,408,-131,-46,97, 559,637,545,-105,-34,99, 1881,545,631,-96,-22,100],
 [5309, -836,869,321,-119,-39,95, -207,752,418,-121,-35,100, 552,663,505,-103,-24,103, 2117,611,565,-90,-24,89],
 [5319, -462,721,405,-117,-33,96, 322,699,426,-98,-29,84, 978,691,445,-102,-14,83, 2121,729,404,-81,-23,95],
 [5326, -410,726,382,-113,-37,71, 297,540,422,-96,-35,82, 955,670,455,-102,-27,76, 2056,771,408,-90,-23,83],
 [5332, -55,533,423,-113,-35,72, 756,481,447,-93,-24,103, 1295,654,448,-95,-20,81, 2175,781,382,-89,-17,96],
 [5339, 147,438,529,-124,-25,80, 624,464,529,-91,-13,102, 1377,717,486,-92,-18,86, 2211,780,359,-92,-21,95],
 [5345, 636,291,491,-119,-24,86, 1060,312,490,-96,-27,95, 1553,611,480,-97,-20,92, 2195,695,330,-96,-21,103],
 [5349, 1115,55,493,-119,-23,86, 1271,164,494,-94,-32,96, 1792,433,491,-83,-32,100, 2446,601,358,-91,-23,105],
 [5354, 2340,-271,499,-109,-18,87, 2491,-11,484,-90,-29,96, 2681,114,459,-79,-31,108, 3176,327,372,-92,-16,107]]
emit_rack('Return',returning,49,.65,stock=counter)
run('film/serials.py')

run('film/extraction.py')
