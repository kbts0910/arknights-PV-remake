"""Generate full-view breakdowns with independent object groups and measured motions."""
from assembly import *
def tile(img,n,label,s=.345):
 p=fit(img,s)
 head=np.full((30,p.shape[1],3),20,'uint8')
 c.putText(head,'F%d     %s'%(n,label),(12,21),0,.54,(202,199,183),1,c.LINE_AA)
 return np.vstack([head,p])
def plate(scene,n,pred,bg=(11,11,12)):
 out=np.empty((1080,1920,3),'uint8');out[:]=bg
 for obj,pose in scene.byframe[n]:
  if pred(obj):draw(out,textures.get(obj['file']),pose,origin=0)
 return out
def panel(scene,n,file,entries):
 cells=[]
 for label,pred in entries:
  q=plate(scene,n,pred)
  cells.append(tile(q,n,label,.385))
 view=np.vstack([np.hstack(cells[i:i+2]) for i in range(0,len(cells),2)])
 save(R/(file+'.jpg'),view)
def sheet(scene):
 panel(scene,4550,'Brass',[
  ('ATMOSPHERE',lambda x:x['z']<24 or 171<=x['z']<=177),
  ('BRONZE',lambda x:40<x['z']<140),
  ('LETTERING',lambda x:x['name'].startswith('Ink')),('ALL LAYERS',lambda x:True)])
 panel(scene,4644,'Suspended',[
  ('BODY AND FACETS',lambda x:24<x['z']<=106),
  ('NEAR CHIPS',lambda x:120<=x['z']<=158),
  ('CYCLE',lambda x:x['name'].startswith('Ink')),
  ('ALL LAYERS',lambda x:True)])
 panel(scene,4697,'Orbit',[
  ('PAINT AND LIGHT',lambda x:x['z']<206),
  ('SOLAR RING',lambda x:x['name'].startswith('InkRing')),
  ('LETTERING',lambda x:x['z']>209),
  ('ALL LAYERS',lambda x:True)])
 boards=[]
 for n in [4619,4637,4644,4657,4670]:
  clean=tile(plate(scene,n,lambda x:x['z']<206),n,'UNLETTERED')
  chips=tile(plate(scene,n,lambda x:145<=x['z']<=158),n,'HOT AND COLD SURFACES')
  boards.append(np.hstack([clean,chips]))
 save(R/'Flights.jpg',np.vstack(boards))
def shadow(scene):
 panel(scene,4809,'Buried',[
  ('SEDIMENT AND SHADOWS',lambda x:x['z']<=37),
  ('BROKEN ARMOUR',lambda x:37<x['z']<=145),
  ('NEAR STONE AND TYPE',lambda x:x['z']>145),
  ('ALL LAYERS',lambda x:True)])
 boards=[]
 for n in [4714,4730,4754,4780,4809]:
  without=tile(plate(scene,n,lambda x:x['z']<=158),n,'UNDERLYING RELIEF')
  actual=tile(plate(scene,n,lambda x:x['z']<182),n,'DARK FOREGROUND STONE')
  boards.append(np.hstack([without,actual]))
 save(R/'Passage.jpg',np.vstack(boards))
 motion()
def motion():
 from depth import move
 from parallax import project
 base=np.full((660,1220,3),18,'uint8')
 colors=[(170,180,73),(125,150,202),(102,135,246),(147,193,228),(205,173,95)]
 labels={'Floor':[401,227],'Profile':[580,609],'Leaf':[1120,575],'Wing':[1460,716],'Fist':[966,932]}
 c.putText(base,'F4714 - F4810     /     SCREEN MOTION RELATIVE TO F4754',(34,45),0,.74,(213,213,209),1,c.LINE_AA)
 c.putText(base,'The same dolly crosses differently oriented surfaces.',(34,79),0,.53,(147,151,163),1,c.LINE_AA)
 report=[]
 for j,(label,p) in enumerate(labels.items()):
  trail=[]
  for n in range(4714,4811):
   dx,dy=project([p],move(label,n))[0]-np.float64(p)
   report.append([n,j,p[0],p[1],dx,dy])
   x=int(168+(n-4714)*9.75);y=int(323-1.31*dx)
   trail.append((x,y))
  c.polylines(base,[np.array(trail,'int32')],False,colors[j],1,c.LINE_AA)
  c.putText(base,label.upper(),(170+j*194,628),0,.55,colors[j],1,c.LINE_AA)
  for n in [4714,4754,4810]:c.circle(base,trail[n-4714],3,colors[j],-1,c.LINE_AA)
 for n in (4714,4737,4754,4778,4810):
  x=int(168+(n-4714)*9.75);c.putText(base,str(n),(x-23,583),0,.53,(182,183,186),1,c.LINE_AA)
 for d in [-120,-60,0,60,120]:
  y=int(323-1.31*d)
  c.putText(base,'%+d px'%d,(34,y+5),0,.5,(159,163,168),1,c.LINE_AA)
  c.line(base,(117,y),(152,y),(90,90,91))
 save(R/'FlightPaths.jpg',base)
 np.savetxt(R/'motion.csv',report,fmt='%.6f',delimiter=',',header='frame,surface,x0,y0,dx,dy',comments='')
if __name__=='__main__':
 for file in sys.argv[1:] or ['collapse','overhead']:
  scene=Scene([D/(file+'.json')],origin=0,h=1080)
  if file=='collapse':sheet(scene)
  elif file=='overhead':shadow(scene)
  print('PROOF',file,flush=True)
