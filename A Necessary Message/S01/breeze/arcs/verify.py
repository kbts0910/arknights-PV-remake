"""Full-aperture check, including the retained snowfield character."""
from plates import *
from Studio.layers import Scene,textures
import time
ACTOR=(1050,112,1330,334)
FLURRY=(958,0,1510,349)
LETTER=(149,167,455,284)
BRISTLE=(943,367,1162,560)
LEFTWIND=(0,109,128,559)
SWORD=(1520,77,1865,426)
AREAS=[(0,0,1920,560),LETTER,BRISTLE,LEFTWIND,SWORD]
def readset(tag):
 p=D/(tag+'.json')
 data=json.loads(p.read_text(encoding='utf8'))
 assert data['remove']==REMOVE
 assert data['origin']==256 and data['h']==560
 assert all(not k.startswith('B04') for k in data['remove'])
 names={t['name']for t in data['layers']}
 assert len(data['layers'])==len(names)
 assert all(l['name'] not in names for l in ORIGINAL)
 scene=Scene([data],256,560)
 assert not (set(scene.byframe)-set(FRAMES))
 assert all(scene.byframe[n] for n in FRAMES)
 for t in data['layers']:
  assert t['z']==50.
  r=BASE/t['file'];assert r.parent==D
  q=textures.get(t['file'])
  h,w,k=q.shape
  assert k==4 and w<=500 and h<=420,t['name']
  assert q[:,:,3].max()>0
  assert all(316<=t[0]<=351 for t in t['keys'])
 print('Verified',len(data['layers']),'small RGBA cels and',len(REMOVE),'replaced intervals.',flush=True)
 return scene
def overlay(n,plane,s):
 out=plane.copy()
 for ob,pose in s.byframe.get(n,[]):
  draw(out,textures.get(ob['file']),pose,256)
 return out
def check(tag):
 s=readset(tag);rows=[];sheets=[];t=time.monotonic()
 for n,source in grab(FRAMES):
  original=render(n,False)
  blank=render(n,True)
  rebuilt=overlay(n,blank,s)
  assert np.array_equal(original[slice0(ACTOR)],rebuilt[slice0(ACTOR)]),('Actor',n)
  if n>=349:
   assert np.array_equal(original[slice0(FLURRY)],rebuilt[slice0(FLURRY)]),('Flurry',n)
  err=[cv.absdiff(source,ref) for ref in [original,rebuilt]]
  metrics=[e[slice0(r)].mean() for r in AREAS for e in err]
  f,g=[gray(im[slice0(BRISTLE)]) for im in [source,rebuilt]]
  rows.append([n,*metrics,np.mean(f<92),np.mean(g<92)])
  if n in POSES or n==333 or n==351:
   print(n,np.round(metrics[:6],2),round(time.monotonic()-t,1),flush=True)
   tiles=np.hstack([block(source,'Reference '+str(n),774),block(rebuilt,'Rebuild '+str(n),774)])
   sheets.append(tiles)
   if len(sheets)==4 or n==351:
    jpeg('proof'+str(n),np.vstack(sheets));sheets=[]
 fields='frame,whole_v8,whole_new,ribbon_v8,ribbon_new,arc_v8,arc_new,west_v8,west_new,east_v8,east_new,arc_lt92_ref,arc_lt92_new'
 np.savetxt(str(QA/'proof.csv'),rows,fmt='%.6f',delimiter=',',header=fields)
 print('mean',np.asarray(rows).mean(0).round(4).tolist())
 print('arc',np.asarray(rows)[15:18].mean(0).round(4).tolist())
 print('max regression',np.max(np.asarray(rows)[:,2]-np.asarray(rows)[:,1]))
 print('All 36 frames preserve the distant figure. F349-351 full old flurry footprint is unchanged.',flush=True)
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else 'layers')
