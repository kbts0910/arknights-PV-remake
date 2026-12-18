"""Validate source-free layer use and inspect native-resolution motion over all 150 exposures."""
from check import *
from hashlib import sha256
def audit(layers):
 needed={}
 assert layers[0]['name']=='P00_Ground'
 for layer in layers:
  p=PROJECT/layer['file']
  assert p.is_relative_to(ART) and p.suffix=='.png' and p.is_file(),p
  assert np.all(np.asarray(layer['keys'])[:,3]>0)
  needed[p]=1
 for n in SPAN:
  active=frames(layers,n)
  for tag in ['P00_Ground','P01_ColdPaper','P02_IvoryPaper','P04_Sash','P06_FallingLock',
              'P12_Hands','P15_Profile','P16_','P17_Fringe','P19_Petal','P19_Glint',
              'P20_LeftVine','P21_RightVine','P30_Top','P30_Foot']:
   assert any(k['name'].startswith(tag) for k in active),(n,tag)
  for word,first,last in [('One',1333,1405),('Blade',1353,1405),('The',1426,1476),('Earth',1429,1476)]:
   found=any(k['name'].startswith('P23_'+word+'_') for k in active)
   assert found==(first<=n<=last),(n,word)
 # The lower counter of B crosses the dark shoulder. Confirm both enclosed spaces.
 for layer in layers:
  if not layer['name'].startswith('P23_Blade_0_B_'):continue
  ink=asset(layer['file'])[:,:,3]
  _,_,rect,_=cv.connectedComponentsWithStats(np.uint8(ink<76))
  assert np.count_nonzero(rect[1:,4]>700)==3,layer['name']
 ground=layers[0]
 h,w=asset(ground['file']).shape[:2]
 for n,x,y,s,a,r in ground['keys']:
  assert x<=0 and y<=-256 and x+s*(w-1)>=1919 and y+s*(h-1)>=823 and a==1 and r==0
 print('All frames have an opaque ground, both bars, portrait, glint, petal, filigree and correct text timing.',flush=True)
 with (QA/'art.sha256').open('w',encoding='ascii') as stream:
  for p in sorted(needed):stream.write(sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(PROJECT).as_posix()+'\n')
 return needed
def inspect(layers,end=1476,resume=False):
 stats=[]
 extra=[]
 pivots=[1329,1333,1334,1353,1355,1357,1403,1405,1406,1429,1430,1431]
 prev=None
 windows={'Face':(739,310,1180,684),'Eyes':(786,390,1118,525),'Hands':(774,762,1210,946),
          'One_The':(50,423,744,664),'Blade_Earth':(1166,423,1897,664),
          'Left_Trim':(2,146,237,943),'Right_Trim':(1592,148,1916,943),
          'Sash':(1468,477,1919,841),'MatteTop':(0,0,1920,132),'MatteFoot':(0,948,1920,1080)}
 sumerr=np.zeros((H,W,3),U);peak=np.zeros((H,W),U)
 cache=QA/'partial_audit.npz';first=1327
 sig=sha256((QA/'art.sha256').read_bytes()+(D/'layers.json').read_bytes()).hexdigest()
 if resume and cache.exists():
  with np.load(cache,allow_pickle=False) as tmp:
   assert str(tmp['digest'])==sig,'Inputs changed, relaunch without --continue'
   stats=tmp['stats'].tolist()
   sumerr=tmp['s'].astype(U);peak=tmp['p'].astype(U);prev=tmp['prev']
   first=int(stats[-1][0])+1
  print('Continue from',first,flush=True)
 assert first<=end<=1476
 for n,org in grab(range(first,end+1)):
  out=render(layers,n)
  if n in pivots:
   extra.append(np.hstack([block(org,'Source %04d'%n,690),block(out,'Reconstruction %04d'%n,690)]))
   if len(extra)>=3:
    dump('timing_%04d'%n,np.vstack(extra))
    extra=[]
  err=cv.absdiff(org,out)
  compact=np.stack([area(im[132:948],(480,204)) for im in (org,out)])
  if prev is None:prev=compact
  motion=cv.absdiff(compact.reshape(-1,480,3),prev.reshape(-1,480,3)).reshape(compact.shape)
  prev=compact
  e=err[:,:,1].astype(U)
  sumerr+=err
  peak=np.maximum(peak,up(area(e,(240,135))))
  d=np.mean(motion,axis=(1,2,3))
  sm=np.mean(cv.absdiff(*compact))
  stats.append([n,err[132:948].mean(),e[132:948].mean(),sm,*d,*[err[y:b,x:r].mean() for x,y,r,b in windows.values()]])
  if n%15==0:print(n,np.round(stats[-1][1:8],3),flush=True)
  if n in (1357,1397,1435) and ('--continue' in sys.argv or end<1476):
   temp=cache.with_suffix('.tmp.npz')
   np.savez(temp,stats=np.asarray(stats),s=sumerr.astype(np.uint16),p=peak,prev=prev,digest=sig)
   temp.replace(cache)
 if end!=1476:
  assert end in (1357,1397,1435)
  return
 assert len(stats)==150 and {q[0] for q in stats}==set(SPAN)
 np.savetxt(str(QA/'audit.csv'),stats,fmt='%.4f',delimiter=',',header='frame,mae_BGR,mae_green,mae_BGR480,source_change480,reconstruction_change480,'+','.join(windows))
 dump('deviation',np.vstack([area(u8(sumerr*(17./len(SPAN))),(1030,579)),area(cv.applyColorMap(u8(peak*2.7),cv.COLORMAP_INFERNO),(1030,579))]))
 result=np.asarray(stats)
 print('mean',np.round(result[:,1:].mean(axis=0),3))
 print('peak',result[np.argmax(result[:,1]),:4])
 print('motion curve correlation (inc. holds)',np.corrcoef(result[1:,4],result[1:,5])[0,1])
 if cache.exists():cache.unlink()
if __name__=='__main__':
 layers=collect(PARTS,True);audit(layers)
 if '--full' in sys.argv:
  end=int(sys.argv[sys.argv.index('--end')+1]) if '--end' in sys.argv else 1476
  inspect(layers,end,'--continue' in sys.argv)
