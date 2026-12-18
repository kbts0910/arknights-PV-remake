"""Lamp, catch and die plate in the slot left behind by the lift."""
def cradle(o):
 def inset(name,x,w,z,h,y,m,start,stop):
  a=mesh(name,[(0,0,0),(w,0,0),(w,0,-h),(0,0,-h)],[(0,1,2,3)],m,o,(x,y,z))
  show(a,(start,stop));return a
 hot=coloranim('Socket • hot plate',[(816,'ffedc0'),(843,'fff3ca'),(939,'fff5d4'),(955,'fcebbb'),(966,'e5d6c9')])
 ink=coloranim('Socket • brown foil',[(816,'c7984d'),(844,'af823e'),(948,'b78d48'),(966,'e5d6c9')])
 inset('Socket / paper',-2.069,.853,3.41,.385,-.015,hot,819,966)
 inset('Socket / rule',-2.061,.809,3.264,.006,-.018,ink,819,966)
 for text,font,d,w,hh in [('RHINE LAB, LLC.','Index',3.377,.544,.059),('NO.001','Label',3.224,.385,.105)]:
  a=typeset(text,font,ink)
  place(a,o,-2.046,d,0,w,hh)
  a.location=(a.location.x,-.022,a.location.y)
  a.rotation_euler.x=pi/2;show(a,(819,966))
 shade=coloranim('Socket • transmitted pool',[(816,'f2bf89'),(836,'f4ce99'),(871,'eed2b2'),(944,'efd2b3'),(966,'e5d6ca'),(982,'e1d5cd')])
 inset('Socket / key',-2.492,.442,3.7,3.05,-.005,shade,816,970)
 inset('Socket / tab',-2.393,.26,3.698,.191,-.009,coloranim('Socket / tab',[(833,'fbe3a5'),(942,'f7dca3'),(973,'f1d1bb')]),815,979)
 v=[(2.389+.064*cos(j*pi/24),-.016,3.546+.064*sin(j*pi/24)) for j in range(48)]
 a=mesh('Socket / lit fastener',v,[tuple(range(48))],flat('Socket • pin light','fffae5'),o)
 show(a,(817,983))
 # Three narrow steps become visible as the view normalises. Their
 # dimensions join the short strip behind the travelling case in shot 03.
 for j in range(3):
  m=flat('Guides • ivory '+str(j),['e4dad4','e1d6cf','e5dcd7'][j])
  q=obj('Guide / step '+str(j+1),boxdata('Step',3.692+j*.016,.077,.057,[m,m,m]),hero,(.009,-.028-.053*j,.028-.043*j))
  show(q,(969,1024))
  t=obj('Guide / folded edge',boxdata('Return',.193,.042,.033,[shade,hot,shade]),q,(-1.607,-.003,.013))
  show(t,(969,1024))
def shelf_print():
 # The short parallel approach reveals the first two lines of the same
 # printed insert, seen through the gap between neighbouring trays.
 ink=coloranim('Inserts • type through plastic',[(681,'ac8d75'),(686,'5f493b'),(691,'4f3827'),
   (696,'b2907b'),(701,'996d4b'),(706,'47372d'),(710,'2a160f'),(722,'2f211b'),
   (726,'66402b'),(731,'b29783'),(737,'c5b4a6')])
 for msg,font,z,w,h in [('RHINE LAB, LLC.','Index',3.364,.555,.061),('NO.001','Label',3.179,.37,.089)]:
  master=typeset(msg,font,ink)
  place(master,None,-1.969,z,0,w,h)
  master.location=(master.location.x,-.008,master.location.y)
  master.rotation_euler.x=pi/2
  master.data.resolution_u=4
  first=True
  for l in [1,0,2]:
   for n in range(-19,5):
    o=master if first else obj('Insert  /  '+msg,master.data)
    first=False
    o.location=master.location
    o.rotation_euler=master.rotation_euler
    o.scale=master.scale
    o.parent=b.data.objects['Lane %+d   /   %+.2d'%(l,n)]
    show(o,(681 if l!=0 else 682,737))
