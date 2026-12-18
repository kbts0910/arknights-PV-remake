"""Nondestructive camera and object overrides on top of painted exposures."""
from study import *
from functools import lru_cache
SETTINGS=D/'adjustments.json'
def defaults():
 tracks={}
 def row(name,a,b,pivot,suffix='',z=(2,201)):
  times=sorted(set((a,(a+b)//2,b)))
  tracks[name]={'prefix':suffix,'z':list(z),'pivot':list(pivot),'keys':[[n,0,0,1,1,0] for n in times]}
 for name,(a,b) in CUTS.items():row(name,a,b,(960,540))
 for label,suffix,pivot,z in [
  ('copper','Crown',(909,392),(66,112)),
  ('hilt','Handle',(1239,384),(73,105)),
  ('collapse','Scarlet',(1423,556),(71,113)),
  ('pediment','Splinter',(911,784),(96,117)),
  ('revolving','Storm',(1312,689),(154,156)),
  ('gripShards','Grip',(1051,299),(139,143)),
  ('volute','Earth',(1053,696),(90,111)),
  ('glints','Sun',(959,700),(137,149)),
  ('fallingStone','Fallen',(876,562),(135,165))]:
  row(label+'Detail',*CUTS[suffix.lower()],pivot,suffix,z)
 for label,b,e,z in [
  ('firstFire',4521,4571,(175,175)),
  ('stormFire',4619,4670,(175,175)),
  ('skyRibbon',4521,4713,(177,177)),
  ('firstType',4521,4618,(218,240)),
  ('repeatedType',4619,4688,(218,240)),
  ('solarRing',4689,4713,(206,206)),
  ('sunType',4689,4713,(218,240)),
  ('crack',4762,4810,(209,209)),
  ('peaceType',4762,4810,(218,240)),
  ('smallPrint',4521,4810,(236,236))]:
  row(label,b,e,(960,540),'',z)
 return tracks
@lru_cache(None)
def config():
 if not SETTINGS.exists():
  SETTINGS.write_text(json.dumps(defaults(),indent=1),encoding='utf8')
 obj=json.loads(SETTINGS.read_text(encoding='utf8'))
 return [q for q in obj.values() if any(k[1:]!=[0,0,1,1,0] for k in q['keys'])]
def apply(o):
 ks=o['keys'];a=ks[0][0];b=ks[-1][0]
 for lens in config():
  if not lens['z'][0]<=o['z']<=lens['z'][1]:continue
  if not o['name'].startswith(lens['prefix']):continue
  controls=lens['keys'];lo=controls[0][0];hi=controls[-1][0]
  if lo>b or hi<a:continue
  px,py=lens['pivot'];py-=256
  rows=[]
  for n in range(a,b+1):
   x,y,s,opacity,angle=state(ks,n)
   k=state(controls,hold(n))
   if k:
    dx,dy,mag,alpha,turn=k
    sn=np.sin(np.radians(turn));cs=np.cos(np.radians(turn))
    u,v=x-px,y-py
    x=px+dx+mag*(u*cs+v*sn);y=py+dy+mag*(-u*sn+v*cs)
    s*=mag;opacity=float(np.clip(alpha*opacity,0,1));angle+=turn
   rows.append(floats([n,x,y,s,opacity,angle]))
  ks=rows
 return dict(o,keys=ks)
if __name__=='__main__':print(len(config()),'adjustments')
