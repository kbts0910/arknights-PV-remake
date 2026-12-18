"""Editable camera offsets, independent for both sides of each dissolve."""
from study import *
from Studio.layers import floats
from functools import lru_cache
import math
@lru_cache(maxsize=1)
def active_rules():
 settings=json.loads((D/'camera.json').read_text(encoding='utf8'))
 rules=[]
 for key,rec in settings.items():
  rows=rec['keys']
  if not rows:continue
  for i,row in enumerate(rows):
   assert len(row)==6 and row[3]>0 and 0.<=row[4]<=1.
   if i>0:assert row[0]>rows[i-1][0]
  if all(row[1:]==[0,0,1,1,0] for row in rows):continue
  rules.append(rec)
 return rules

def offset(track,n):
 t=hold(n)
 return state(track,max(track[0][0],min(t,track[-1][0])))
def adjust(obj,controls=None):
 if controls is None:controls=active_rules()
 rules=[r for r in controls if obj['name'].startswith(r['prefix']) and r['z'][0]<=obj['z']<=r['z'][1]]
 if not rules:return obj
 poses=[]
 a=obj['keys']
 for n in range(a[0][0],a[-1][0]+1):
  x,y,s,k,angle=state(a,n)
  for rec in rules:
   u,v=rec['pivot']
   dx,dy,scale,opacity,turn=offset(rec['keys'],n)
   p=math.radians(turn)
   r,h=scale*math.cos(p),scale*math.sin(p)
   ax=x-u;ay=y+256.-v
   x=u+dx+ax*r+ay*h
   y=v-256.+dy-ax*h+ay*r
   s*=scale;k*=opacity;angle+=turn
  poses.append(floats([n,x,y,s,k,angle]))
 return dict(obj,keys=poses)
def edited(scene):
 if not active_rules():return scene
 return Scene([dict(layers=[adjust(obj) for obj in scene.layers])])
def verify():
 mock={'name':'NearBadge','z':43,'keys':[[3928,300,144,1,1,0],[3933,300,144,1,1,0]]}
 settings=dict(prefix='Near',z=[40,65],pivot=[300,400],keys=[[3928,0,0,1,1,0],[3932,8,-4,1.1,.8,25.]])
 rows=adjust(mock,[settings])['keys']
 assert rows[2][1:]==rows[3][1:]
 assert rows[-1][1:]==[308,140,1.1,.8,25.]
 print('Camera controls verified')
if __name__=='__main__':verify()
