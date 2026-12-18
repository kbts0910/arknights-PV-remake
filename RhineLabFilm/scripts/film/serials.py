"""Individually numbered sleeves, carried through the macro lens."""
section('01d    Translucent sleeves / the serial pass')
serial_shell=C
m,t,out=shader('Ivory / nickel edging','e1d1bd')
generated=node(t,'TexCoord',-1932,-287).outputs['Generated']
groove=sep(t,generated,0,-1694,-423)
lip=sep(t,generated,1,-1694,-845)
edge0=sep(t,generated,2,-1736,-1193)
face=node(t,'LayerWeight',-1562,587).outputs['Facing']
coat0=mixlist(t,face,[(0,'eddbc1'),(.29,'d3bf9d'),(.67,'bfa47e'),(.82,'af936a'),(.953,'88735f'),(1.,'e7decd')],-1218,564)
rail0=mixlist(t,groove,[(0.,.66),(.017,.31),(.042,.21),(.21,.032),(.75,.018),(.861,.041),(.947,.112),(.984,.217),(1,.387)],-1455,-277)
ledge=mixlist(t,lip,[(.0,.802),(.06,.163),(.28,.023),(.70,.031),(.92,.136),(.98,.44),(1.,.63)],-1448,-712)
side0=mixlist(t,edge0,[(.0,0.),(.026,.104),(.185,.213),(.514,.03),(.695,.187),(.967,.116),(1.,0.)],-1460,-1248)
weight0=mathnode(t,'ADD',mathnode(t,'ADD',ledge,rail0,-963,-357),side0,-743,-583,True)
rim0=mix(t,weight0,coat0,col('f7f0e7'),-526,407)
wire(t,rim0,out)
lighting(m,t,variable(t,[(5280,.611),(5291,.629),(5294,.748),(5299,.617),(5305,.778),(5314,.861),(5317,.811),(5320,.696),(5322,0.)],'Reflection'))
block('Refractive jacket',0,0,96.8,69.1,3.59,m,0,None,.41,3)
for sign in (-1,1):
 border('Seam',-47.38,-33.84,94.76,67.68,glass('ede6db',.426),.322,sign*1.908)
 border('Near seam',-47.95,-34.16,95.9,68.32,glass('645652',.265),.236,sign*1.925)
s.collection.children.unlink(C)
section('03    Service bay / fasteners')
blind=C
block('Inset',21.12,-34.62,4.25,5.43,4.11,glass('d9c8b8',.84),0,None,.3)
for k1 in (-1.,1.):
 tile('Ruling',18.21,-43.6,12.56,.328,'f4edde',k1*1.87)
 bolt=sphere('Stud',(21.87,-41.48,k1*1.97),1.52,pins,u=16,v=12)
 bolt.scale.z=.296
s.collection.children.unlink(C)
section('03    Service bay / over the serial numbers')
# Pivot x,y at the first legible sticker. Neighbour offsets are in the
# lens plane; the final four channels are depth and the optical tangent.
serial_pan=[
 [5281, -7.,310,351,278,91,91,-77,4,77],
 [5285, -4.,319,361,284,87,76,-77,35,73],
 [5287, -2.,355,198,296,91,72,-67,48,64],
 [5289, 0.,432,35,327,94,73,-62,51,55],
 [5290, 1.,505,111,327,94,78,-61,48,56],
 [5291, 2.,560,220,318,111,79,-64,38,61],
 [5292, 2.,312,211,324,118,81,-61,24,45],
 [5293, 3.,383,314,321,115,86,-65,17,51],
 [5294, 4.,457,420,307,103,91,-68,9.2,54.1],
 [5295, 5.,529,517,302,107,97,-69.6,.7,57.5],
 [5296, 6.,599,611,295,102,98,-72,-11,59],
 [5297, 7.,684,681,293,89,99,-74,-21,59.5],
 [5298, 8.,744,767,278,88,106,-74,-25,66],
 [5299, 8.,536,745,281,84,110,-76,-28,57],
 [5301,10.,719,887,271,83,110,-79,-27,67],
 [5304,13.,1030,1240,275,87,98,-87,-26,73],
 [5306,15.,1252,1479,316,75,78,-91,-11,78],
 [5308,17.,1290,1516,487,68,54,-81,6,83],
 [5310,18.,1136,1540,598,43,50,-61,7,74],
 [5312,19.,1159,1527,670,37,51,-54,6,66],
 [5314,20.,1293,1519,677,53,57,-58,1,64],
 [5317,21.,1393,1652,549,41,63,-68,7,62],
 [5321,22.,974,2426,538,136,84,-83,1,72],
 [5324,22.,1109,3100,512,211,116,-87,-17,79]]
serial_rail=group('Serial numbers',p=cam)
serial_rail.scale=(.254,)*3
def foil(j,mount,first,last):
 panel=group('NO.%03d'%j,13.43,-32.8,1.917,mount)
 panel.rotation_euler.z=pi
 panel.scale=(.844,.973,1.)
 tile('Adhesive',0,0,15.42,6.52,'e3dacc',0,panel)
 text('RHINE LAB, LLC.',-7.15,-2.67,10.83,1.31,'554a40',.037,panel,'Index')
 tile('Rule',0,-.64,14.1,.125,'84715f',.041,panel)
 tile('Rule',0,2.78,14.1,.093,'84715f',.041,panel)
 text('NO.%03d'%((j-1)%10+1),-7.08,-.06,8.91,2.28,'6f594a',.046,panel,'Label')
 tile('Code',5.39,-2.41,3.07,1.05,'5f4c3f',.051,panel)
 text('INFO',4.35,-1.69,2.49,.664,'69574a',.056,panel,'Index')
 logo('Ticket',5.27,1.264,3.615,'685649',.067,panel)
 visibility(panel,(first,last))
def mount_kit(j,parent,start,end):
 for label,kit in [('Heel and tongue',blind)]:
  carrier=group(label,p=parent)
  carrier.instance_type='COLLECTION';carrier.instance_collection=kit
  show(carrier,(start,end))
def place_serial(j,f,opt,cx,cy):
 phase,px,py,dx,dy,d,theta,q,ang=[rail(f,serial_pan,h) for h in range(1,10)]
 offset=j-phase
 x=px+dx*offset+30*smooth(offset,2,3)+47*smooth(offset,.5,2.1)
 y=py+dy*offset
 d*=1+.023*offset+.004*offset**2
 d*=1+.205*(1-smooth(f,5291,5294))
 d*=1-.143*smooth(f,5302,5307)*(1-smooth(f,5314,5319))
 d*=1-.19*smooth(f,5298,5307)*(1-smooth(f,5312,5318))
 line=Vector((x-cx,cy-y,-opt))*(d/1920.)
 eye=line.normalized()
 # The nearest two volumes pass through grazing incidence about four
 # frames apart. These move off the right of the gate before the pull.
 enter=smooth(f,5305,5309)*(1-smooth(f,5316,5320))
 theta-=23.*enter*smooth(offset,-.7,1.05)
 w=radians(theta-2.1*max(-4,min(5,offset)))
 T=Vector((cos(w),-sin(w),0))
 T=(T-eye*T.dot(eye)).normalized()
 rise=radians(q-1.08*offset-7.2*(1-smooth(f,5291,5294)))
 edge=smooth(f,5298,5309)
 z=-radians(ang+min(49,max(-19,offset*17.7))+edge*(-12+8*sin(offset)))
 Y=T*cos(rise)+eye*sin(rise)
 X=-T.cross(eye)*cos(z)-(eye*cos(rise)-T*sin(rise))*sin(z)
 orient=Matrix((-X,-Y,X.cross(Y))).transposed().to_quaternion()
 return line+X*13.43+Y*32.8-X.cross(Y)*1.917,orient
markings={}
for t1 in range(10):
 section('Numbered stamps / %02d'%t1)
 markings[t1]=C
 foil(t1,None,5176,5965)
 s.collection.children.unlink(C)
section('03    Printed labels and spines')
for j in range(-10,28):
 first=max(5281,5290+j-9);last=min(5323,5290+j+9+max(0,j-8)//2)
 if last<first:continue
 sleeve0=group('Volume %03d'%j,p=serial_rail)
 sleeve0.rotation_mode='QUATERNION'
 jacket=group('Cassette • upright',p=sleeve0)
 jacket.instance_type='COLLECTION';jacket.instance_collection=serial_shell
 jacket.scale=(.534,1.298,1.)
 show(jacket,(first,last))
 mount_kit(j,sleeve0,first,last)
 label=group('Deposit No.%03d'%((j-1)%10+1),p=sleeve0)
 label.instance_type='COLLECTION';label.instance_collection=markings[j%10]
 if max(5288,first)<=last:show(label,(max(5288,first),last))
 else:label.hide_render=True;label.hide_viewport=True
 prior=None
 for f,_,_,optic,shiftx,shifty in camposes:
  if f<first or f>last:continue
  point0,ori=place_serial(j,f,optic*1920/36,960-shiftx*1920,540+shifty*1920)
  if f<=5288:
   t=smooth(f,5281,5288)
   p0,q0=handoff[min(j,-3),f]
   v0=p0.copy()
   if j>-3:v0.x+=(j+3)*.37*21
   point0=(v0/.254).lerp(point0,t)
   if q0.dot(ori)<0:q0.negate()
   ori=q0.slerp(ori,t)
   size(sleeve0,f,lerp(.37/.254/.534,1,t),lerp(.37/.254/1.298,1,t),lerp(.37/.254,1,t))
  if prior and prior.dot(ori)<0:ori.negate()
  prior=ori.copy()
  key(sleeve0,'rotation_quaternion',f,ori)
  key(sleeve0,'location',f,point0)
