"""Check every holdout, then compare the 52 drawing changes at full aperture."""
from western import *
from ice import plate
from Studio.layers import Scene,textures
import time
FAN=(1570,137,1869,308)
RUSH=(1560,145,1850,338)
AREAS=[(0,0,1920,560),EAST,RECT,FAN,RUSH]
def readset(tag):
 p=D/(tag+'.json')
 data=json.loads(p.read_text(encoding='utf8'))
 assert data['remove']==REMOVE
 assert data['origin']==256 and data['h']==560
 assert len(REMOVE)==20 and all(k.startswith(('A02_Spindrift_','Dry_Brush_'))for k in REMOVE)
 names={t['name']for t in data['layers']}
 assert len(data['layers'])==len(names)
 assert all(l['name'] not in names for l in ORIGINAL)
 scene=Scene([data],256,560)
 assert not (set(scene.byframe)-set(FRAMES))
 for t in data['layers']:
  assert t['z']==50.
  r=BASE/t['file'];assert r.parent==D
  q=textures.get(t['file'])
  h,w,k=q.shape
  assert k==4 and w<=500 and h<=500,t['name']
  assert q[:,:,3].max()>0
  assert all(56<=t[0]<=216 for t in t['keys'])
 print('Verified',len(data['layers']),'small RGBA cels and',len(REMOVE),'replaced intervals.',flush=True)
 return scene
def overlay(n,plane,s):
 out=plane.copy()
 for ob,pose in s.byframe.get(n,[]):
  draw(out,textures.get(ob['file']),pose,256)
 return out
def check(tag):
 s=readset(tag);rows=[];sheets=[];t=time.monotonic()
 for n in FRAMES:
  items=s.byframe.get(n,[])
  if not items:continue
  shield=cover(n)
  for ob,k in items:
   src=textures.get(ob['file'])
   x,y,w,h=int(k[0]),int(k[1]),src.shape[1],src.shape[0]
   assert k==[x,y,1.,1.,0.]
   assert np.all((src[:,:,3]==0)|(shield[y:y+h,x:x+w]==0)),(n,ob['name'])
 print('All 161 frames keep every protected hilt, blade, clothing and foot pixel clear.',round(time.monotonic()-t,1),flush=True)
 for n,source in grab(POSES):
  blank=plate(n,True)
  original=plate(n,False) if any(a<=n<=b for a,b in REMOVE.values())else blank
  rebuilt=overlay(n,blank,s)
  shield=cover(n)>0
  assert np.array_equal(blank[shield],rebuilt[shield]),('Pose and sword',n)
  err=[cv.absdiff(source,ref) for ref in [original,rebuilt]]
  metrics=[e[slice0(r)].mean() for r in AREAS for e in err]
  roi=RUSH if n==172 else FAN
  density=[np.mean(gray(im[slice0(roi)])<92)for im in (source,original,rebuilt)]
  rows.append([n,*metrics,*density])
  print(n,np.round(metrics[:6],2),round(time.monotonic()-t,1),flush=True)
  tiles=np.hstack([block(source,'Reference '+str(n),774),block(rebuilt,'Rebuild '+str(n),774)])
  sheets.append(tiles)
  if len(sheets)==4 or n==POSES[-1]:
   jpeg('proof'+str(n),np.vstack(sheets));sheets=[]
 fields='frame,whole_old,whole_new,east_old,east_new,west_old,west_new,fan_old,fan_new,rush_old,rush_new,lt92_ref,lt92_old,lt92_new'
 np.savetxt(str(QA/'proof.csv'),rows,fmt='%.6f',delimiter=',',header=fields)
 print('Worst local change for left, right',np.max(np.asarray(rows)[:,6]-np.asarray(rows)[:,5]),np.max(np.asarray(rows)[:,4]-np.asarray(rows)[:,3]))
 print('mean',np.asarray(rows).mean(0).round(4).tolist())
 for n in (75,81,96,106,109,112,172,190,215):
  print('focus',np.asarray(rows)[POSES.index(n)].round(4).tolist())
 print('max regression',np.max(np.asarray(rows)[:,2]-np.asarray(rows)[:,1]),flush=True)
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else 'layers')
