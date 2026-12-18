"""Record camera controls and render independent panels for the two crossings."""
from cross import *
from assembly import load
def coordinate(p):
 row=[]
 for x,y in p:row.extend([round(x,3),round(y+132,3)])
 return row
def trace():
 rig0=Rig(0);rig1=Rig(1)
 data=[]
 for n in range(FIRST,LAST+1):
  row=[n,hold(n)]
  if n<=4017:
   row+=coordinate(rig0.project([1051,342,1408,105],n))
   row+=coordinate(rig0.project([717,315],n,1))
  else:row+=['']*6
  if 4008<=n<=4087:
   row+=coordinate(rig1.project([1071,127,935,514],n))
   row+=coordinate(rig1.project([716,318],n,1))
   row+=coordinate(rig1.project([1061,628,1644,333],n,2))
  else:row+=['']*10
  if 4081<=n<=4113:
   for name in ARCH:
    p=position(name,n)
    row+=coordinate([p[:2]]) if p is not None else ['','']
   row+=coordinate([LIGHT[n]]) if n in LIGHT else ['','']
  else:row+=['']*16
  if 4008<=n<=4017 or 4081<=n<=4087:row.append(lookup(n))
  else:row.append('')
  data.append(row)
 names=['frame','pose']
 for label in ['NearBrow','NearGrip','NearCloud','FarBrow','FarHand','FarCloud','GateLamp','Needle',*ARCH,'StreetLamp']:
  names+=[label+'X',label+'Y']
 names.append('Dissolve')
 assert all(len(r)==len(names) for r in data)
 (R/'projection.csv').write_text(','.join(names)+'\n'+'\n'.join(','.join(map(str,r)) for r in data),encoding='utf8')

def select(scene,n,test,background=(39,37,35)):
 im=np.empty((816,1920,3),'uint8');im[:]=background
 for obj,pose in scene.byframe[n]:
  if test(obj['name'],obj['z']):draw(im,textures.get(obj['file']),pose)
 return im
def panel(p,caption,width=634):
 q=fit(p,width/p.shape[1])
 band=np.full((32,width,3),21,'uint8')
 c.putText(band,caption,(11,22),0,.53,(204,212,224),1,c.LINE_AA)
 return np.vstack([band,q])
def crossproof():
 rows=[]
 for k,ns in enumerate(([4009,4013,4016],[4082,4085,4087])):
  old,new=scenes(k)
  mix=Scene([deck(k)/'layers.json'])
  for n in ns:
   a=old.render(n)
   b=new.render(n)
   q=under(mix,n,a.copy())
   rows.append(np.hstack([panel(p,str(n)+'   '+label,572) for p,label in [(a,'OUTGOING'),(b,'INCOMING'),(q,'COMPOSITE')]]))
 save(R/'ExposurePlanes.jpg',np.vstack(rows))
def isolate():
 f=palace(1);near=palace(0)
 rows=[]
 for shot,n in [(near,3912),(near,3970),(near,4007),(f,4018),(f,4044),(f,4080)]:
  out=[]
  for name,lo,hi in [('SKY',2,13),('BRONZE',41,61),('LIGHT',65,66),('WALL',70,99)]:
   if not shot is f and name=='WALL':name='EMBERS';lo=15;hi=18
   p=select(shot,n,lambda name,z:lo<=z<=hi)
   out.append(panel(p,str(n)+'   '+name,455))
  rows.append(np.hstack(out))
 save(R/'Foundry.jpg',np.vstack(rows))
 rows=[]
 for n in [4018,4044,4067,4080]:
  a=select(f,n,lambda name,z:z<70 and not name.startswith('Wall'))
  b=select(f,n,lambda name,z:z<=13 or name.startswith('Wall'))
  q=f.render(n)
  sl=np.s_[388:604,855:1087]
  rows.append(np.hstack([panel(p[sl],str(n)+'   '+title,375) for p,title in [(a,'GAUNTLET'),(b,'RAMPART'),(q,'BOTH')]]))
 save(R/'Gauntlet.jpg',np.vstack(rows))
 pan=Scene([ART/'layers.json'])
 rows=[]
 for n in [4085,4088,4092,4095,4097,4100,4112]:
  wall=select(pan,n,lambda name,z:z<=48)
  walkers=select(pan,n,lambda name,z:z>=64,background=(102,127,176))
  merged=pan.render(n)
  rows.append(np.hstack([panel(p,str(n)+'   '+title,545) for p,title in [(wall,'PAN'),(walkers,'FOREGROUND'),(merged,'STREET')]]))
 save(R/'StreetDepth.jpg',np.vstack(rows))
if __name__=='__main__':
 trace();isolate();crossproof()
