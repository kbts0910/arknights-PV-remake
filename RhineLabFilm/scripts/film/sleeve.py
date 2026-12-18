"""Moulded jacket, label, caps and rack. Units of the drawing correspond to
the straight-on cover at 1045. Width, top edge, height to the inner rim
and keystone are solved from the motion of the jacket, apart from the reels.
"""
section('03    Sleeve / departing case')
case=group('X-001 / cover')
panel=group('Face / stock',-938,-136,0,case)
flange=group('Channel / top',p=panel)
register=group('Sheet / 001',p=panel)
cover_track={int(f):v for f,v in read('film/cover.json').items()}
def jacket(f):
 x,y,w,h,e=cover_track[f]
 # Projected corners of a real slab. Top centre is the datum.
 A=1.+145./4000
 dy=h+(y+h-540)*e
 shift(case,f,960+(x+w*.5-960)*A,540+(y-540)*A,-145)
 size(case,f,w*A/1584,hypot(dy,4000*e)*A/1050,A*w/1584)
 rot(case,f,180*atan2(4000*e,dy)/pi)
 # Small displacements of the polished lip and the sticker.
 shift(flange,f,0,sample(f,[(1025,-8.2),(1029,-7),(1034,-3.7),(1040,-1.6),(1045,0),(1052,1.5)]))
 shift(register,f,-.15,sample(f,[(1025,2.49),(1031,1.79),(1036,.57),(1045,0),(1053,-.55)]))
for f in range(1025,1059):jacket(f)
def tint(c,other,weight):
 return bytes(round(lerp(a,z,weight)) for a,z in zip(bytes.fromhex(c),bytes.fromhex(other))).hex()
specific={}
def screen(c,early=None):
 # Cast plastic catches a warmer key light when the viewer moves closer.
 # Clear the printing and plate together, in display-referred values.
 if not isinstance(c,str):return c
 k=(c,early)
 if k not in specific:
  if early==None:early=tint(c,'eae5e2',.181)
  tones=[(1025,early),(1029,tint(early,c,.359)),(1037,c)]
  tones.extend((f,tint(c,'eae5e2',(f-1048)/10)) for f in range(1048,1059))
  m=coloranim('X-001 / '+c,tones);m.diffuse_color=col(c)
  specific[k]=m
 return specific[k]
def fade_ink(t,pigment):
 # Shader lights and glints use a linear-light dissolve.
 c=variable(t,[(1048,0),(1051,.241),(1055,.629),(1058,1)],'Clearing',-15,-523)
 return mix(t,c,pigment,col('eae5e2'),350,30)
def tool(name,pts,c,width,z,p=panel,closed=False):
 return stroke(name,pts,screen(c),width,z,p,closed)
def arc(x,y,rad,a,z,n=19):
 return [(x+rad*cos(radians(lerp(a,z,j/n))),y+rad*sin(radians(lerp(a,z,j/n)))) for j in range(n+1)]
def translated(pts,x,y):
 return [(a+x,b+y) for a,b in pts]
# Pigmented resin, shallow step at the top, and inset lap all along the perimeter.
body=block('Pressing / 1584',938,667.4,1584,1059.6,17,screen('e0d7cf','e2dcd5'),-8.55,panel,4.1,6)
plate('Frame / crown',147,136,1581,89,screen('d8cec3','dfd6d0'),.07,flange)
plate('Frame / left',147,209,134,972,screen('dcd0c5','e0d9d4'),.32,panel)
poly('Inlay / return',[(165,399),(194,399),(230,354),(230,251),(260,219),(284,219),(284,1183),(165,1183)],screen('ded3c7','e1d9d3'),.4,panel)
poly('Inlay / right',[(1652,211),(1664,201),(1728,161),(1728,1183),(1551,1183),(1659,1010),(1659,426),(1643,397),(1643,249),(1615,223)],screen('e2d8d1','e3dbd7'),.21,panel)
guide_dark=screen('92765c','b5a49c')
guide_tan=screen('a18a76','b2a49a')
guide_hot=screen('fffdfc','f9f4ef')
# Top bars, inset and two spring catches. Thin curved profiles make two highlights.
top=[(151,136),(1676,136)]
tool('Parting seam',top,'957959',1.6,1.15,flange)
for y,w,c,z in [(143.3,1.5,'e2d2bd',1.32),(146,4.3,'806444',1.29),(149.3,1.5,'8d7259',1.3)]:
 tool('Upper rail',[(157,y),(1675,y)],c,w,z,flange)
side=[(1716,203),(1716,1185),(201,1185)]
for x0,y0,w,c,z in [(5,4,2,'b7a697',.74),(2,1,2.6,guide_hot,1),(-1,-1,2.1,'967659',1.12),(-6,-9,1.6,'a58b79',1.3)]:
 tool('Lipped edge',translated(side,x0,y0),c,w,z)
for x,w,c in [(155,3.6,'c3b1a1'),(160.3,4.2,guide_hot),(164.7,1.8,'886d52')]:
 tool('Vertical light',[(x,146),(x,1150)],c,w,1.42)
left=[(159,399),(192,399),(229,355),(229,250),(261,218),(376,218),(407,201),(716,201),(750,218),(1050,218)]
right=[(1340,218),(1517,218),(1555,190),(1651,190)]
for line in [left,right]:
 for offset,d,w,c in [(0,1.32,3.5,guide_dark),(3.2,1.51,1.22,'f1ddca'),(5,1.66,1.3,guide_tan)]:
  tool('Catch / turn',translated(line,0,offset),c,w,d,flange)
tool('Beaded joint',[(230,249),(230,354)],guide_hot,3.54,3.2,flange)
path=[(224,189),(185.8,228),*arc(198.1,293,12.3,180,0),(210.4,232),(237,206),(291,206),*arc(291,194,12,90,-90),(219,182)]
for offset,d,w,c in [(2.7,2.3,4.1,guide_dark),(0,3.2,2.1,guide_tan),(-1,3.9,1.14,'fff7ed')]:
 tool('Index channel',translated(path,0,offset),c,w,d,flange)
for x in [187,209.3]:tool('Bracket / catch',[(x,235),(x,293)],guide_hot,2.05,4.1,flange)
plate('Index / folded tab',210.7,136.1,80.5,63,screen('ccb4a4','cdb3a3'),5.7,flange)
plate('Index / lip',210.7,136.3,80.5,3.5,guide_hot,6,flange)
for j in (1,-1):
 xp=1194.2
 pts=[(1062,225),(1049,212),*arc(1057,204,11.3,135,303),(1087,214),(1133,214),*arc(1133,225,11,270,450),(1080,236),(1062,225)]
 if j==-1:pts=[(2*xp-x,y) for x,y in pts]
 poly('Spring / seat',pts[:-1],screen('e0d8d2','e1d9d5'),2.4,flange)
 tool('Spring / shoulder',translated(pts,0,2),'b19c88',4,2.61,flange)
 tool('Spring / gleam',translated(pts,0,1),'eee4da',1.1,3.67,flange)
 tool('Spring / hook',pts,guide_dark,2.14,3.73,flange)
joint=[(285,259),(318,226),(1058,226),(1081,234),(1308,234),(1328,226),(1622,226),(1647,252)]
for y,c in [(0,'a08a74'),(2.1,'e8ddd0'),(5.4,'8d7157')]:
 tool('Inset / top',translated(joint,0,y),c,1.74,3.8,flange)
turn=[(285,259),(285,1117),(307,1137),(1529,1137),(1668,1011),(1668,419),(1648,392),(1648,252)]
for dx,dy,w,c,z in [(0,0,2,'9b8574',1.4),(4,-10.3,2.7,'856949',1.48),(10,-4,2.95,'fffdf6',1.34)]:
 path=[(x+(dx if x<938 else -dx),y+(dy if y>650 else 0)) for x,y in turn]
 tool('Lapped edge',path,c,w,z)
for x0,y0,y1,w in [(287.8,262,1111,3),(292,267,1111,2.1),(1644.9,258,392,6),(1664,425,1007,5.2),(1658,425,1009,2.2)]:
 tool('Polished return',[(x0,y0),(x0,y1)],guide_hot,w,2.91)
for x in [429,478]:
 plate('Press mark',x,1011,7.75,17,screen('82644e'),1.02,panel)
 plate('Deboss cut',x,1011,1.81,17,screen('bdab9d'),1.15,panel)
# Short diagonal vents and concentric guide bushing.
for rad,c,w in [(48,'997d66',2.2),(45.3,'e6dacf',2.6),(43.1,'a38b77',2.86),(37.2,'967963',1.44),(17,'8b7059',4.41),(10,'eddfd1',3.3),(8,'927964',3.81),(4.56,'fffdf6',2.1)]:
 orbit('Bushing',1504,1033,rad,screen(c),w,1.22,panel)
for i in range(11):
 x=1203+26.5*i
 pts=[(x,1094),(x+34,1043),(x+55.6,1043),(x+20.2,1094)]
 c=coloranim('Shutter blade',[(1025,'e4dcd6'),(1034,'ece3da'),(1043,'eee7dd'),(1058,'eae5e2')])
 poly('Vent',pts,c,4.08,panel)
 for k in [0,1]:
  a=coloranim('Shutter edge',[(1025,'7f6356'),(1036,'705446'),(1043,'c8b6ab' if k==0 else 'e3dbd6'),(1049,'e7e0db'),(1058,'eae5e2')])
  tool('Vent / reflection',pts[k:k+2],a,1.75 if k==0 else 2.53,4.69,panel)
ran=screen('b9a99b')
for y in [1163,1174,1184]:
 plate('Lock / recess',1335,y,169,7.2,screen('e5ddd7'),2.8,panel)
 plate('Lock / recess',1335,y+6.9,170,1.3,ran,3,panel)
run('film/cast_type.py')
run('film/bolts.py')
visibility(case,(1025,1058))
tag(1025,'Travel through X-001');tag(1056,'Sleeve clears');tag(1091,'Rotation');tag(1303,'Push through')
