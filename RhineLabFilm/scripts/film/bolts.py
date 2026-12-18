"""Polished flush fasteners and the three steps under the case."""
def recess(x,y,q,parent,hand):
 seat=group('Bolt / recess',x,y,2,parent);seat.scale=(q,q,q)
 seat.rotation_euler.z=0 if hand>0 else pi
 disc('Bolt / clear seat',0,0,37.5,screen('dbd1c6','ded1cb'),.38,seat)
 for rad,w,c,a,z in [(39,5.7,'9b826c',-111,43),(36.4,1.47,'dfc7b4',-118,36),(33.1,2,'e3d0bc',-120,41),
                    (35.6,4.3,'fedfcc',93,169),(36.5,1.67,'9c8168',87,222),(37.7,2.45,'957860',149,245)]:
  orbit('Bolt / rounded notch',0,0,rad,screen(c),w,1.17,seat,start=a,end=z)
 metal=[screen(c,c) for c in ('797074','f3e6d8','af9b88','fff8fa','aaa2b0','777587','655f69')]
 spin_mesh('Bolt / rim',[(25.75,1,0),(23.8,1.6,1),(22.4,2.6,2),(21.3,3.8,3),(18.4,4.51,4),(16.7,4.2,5),(14.93,4.1,6),(14.,4.1,6)],metal,seat,n=72,loop=False)
 disc('Bolt / bead',0,0,14.7,metal[-1],4.16,seat)
 for a,w,z,rad,c in [(-78,3.8,42,19.6,'dbcdd3'),(29,5.8,185,18.96,'fffbfa'),(171,1.84,270,17.3,'ece2e9'),(164,2.13,281,21.2,'fffdec')]:
  orbit('Bolt / light',0,0,rad,screen(c,c),w,4.85,seat,start=a,end=z)
 ph=radians(-54) if hand>0 else radians(-58)
 pts=[(-10,-2),(-2,-2),(-2,-10),(2,-10),(2,-2),(10,-2),(10,2),(2,2),(2,10),(-2,10),(-2,2),(-10,2)]
 pts=[(i*cos(ph)-j*sin(ph),j*cos(ph)+i*sin(ph)) for i,j in pts]
 poly('Bolt / key',pts,screen('575361','777584'),4.81,seat)
 tool('Bolt / key rim',translated(pts,.71,1.2),'373340',3.58,4.9,seat,True)
 tool('Bolt / key rim',pts,screen('e4dfea','dbd8e1'),2.07,6.23,seat,True)
 for x,y in [(6.3,5.1),(-4.7,-4.1)]:
  disc('Bolt / gleam',x,y,2,screen('fffaff'),7.47,seat)
 return seat
cap=recess(1689.6,179.72,1.,panel,1)
for f in range(1025,1059):
 shift(cap,f,1689.6,sample(f,[(1025,176.7),(1032,177.46),(1045,179.72),(1052,181.3)]))
recess(185,1154,.956,panel,-1)
band=group('Stack under X-001',0,0,-19, panel)
for j in range(3):
 y=1196.9+j*17.2
 plate('Guide',354-j*3,y,1168+6*j,18,gradient('Guide / nacre',[(.0,'e6dcd6'),(.49,'ddd2cb'),(.92,'e7ded9')]),-j*.2,band)
 plate('Catch',400,y+3,63,11,gradient('Tab / nacre',[(0,'d8c7be'),(.657,'decfc9'),(1,'f5f1ec')]),1,band)
for j in range(2):
 y=1248+j*35.4
 plate('Shelf',163-23*j,y,1550+j*47,36,gradient('Tray / shoulder',[(0,'d6c7bf'),(.21,'e5ddd7'),(.62,'ded3cb'),(1,'e7dfd9')]),-j,band)
 plate('Catch',222,y+6,83,24,gradient('Tab / top slot',[(0,'decec6'),(.6,'d5c5bd'),(.72,'f1ece7'),(1,'fff7ed')]),.8,band)
plate('Shelf / next',139,1318.7,1593,274,screen('d2c4bb'),0,band)
recess(1698,1330,.86,band,1)
