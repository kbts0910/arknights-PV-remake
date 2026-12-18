"""Re-register held ink cels onto a two-link walk. All output lives in gait3.
Run python -B gait3/tune.py after measure.py. No original frame is used as artwork.
"""
from metrics import *
from copy import deepcopy
import math
TIMES=[56,59,62,65,68,71,75,77,81,84,87,90,93,96,99,102,106,109,112,115,118,121,124,127,131,134,137,140,143,146,149,152,156,159,162,165,168,172,174,177,181,184,187,190,193,197,199,202,206,209,212,215,218,221,224,227,231,234,237,240,243,246,249,252,256,259,262,265,268,271,274,277,281,284,287,290,294,296,299,302,306,309,312,315,319,321,324,327]
def key(n):
 i=np.searchsorted(TIMES,n,side='right')-1
 return (TIMES[i]+TIMES[i+1]-1)//2 if n<324 else n
def ink(img,b):return cv.GaussianBlur(img,(0,0),2.6 if b else 1.6)
def fit(a,b):
 return np.abs(a-b).sum()/(a.sum()+b.sum()+1e-5)
def tp(l):return int(l['file'].split('_')[-1][:-4])
def norm(v):return v/max(1e-5,np.linalg.norm(v))
def decide(b,held,source):
 # Dynamic programming balances source registration against per-cut shape change.
 keys=[t for t in catalog(b) if t<=324]
 art={t:samplekey(t,b) for t in keys}
 proxies={t:proxy(*art[t]) for t in keys}
 soft={t:ink(p,b) for t,p in proxies.items()}
 ref={n:ink(matte(raw[n],b),b) for n in held if n in raw}
 change=np.array([[fit(soft[t],soft[u]) for u in keys] for t in keys])
 # Only penalize abrupt outline jumps on a cut, preserve gusts and direction changes.
 costs=np.clip(change-.104,0,None)*.39
 costs+=np.eye(len(keys))*.057
 dist=np.zeros(len(keys));prev=[]
 for n in held:
  refn=ref[n] if n in ref and (n>=228 if b else 81<=n<219) else soft[source[n]]
  c=np.array([fit(refn,soft[t])+(.032 if t!=source[n] else 0) for t in keys])
  if n>=324:c+=np.array([0 if t==324 else 10 for t in keys])
  joint=dist[:,None]+costs
  prev.append(joint.argmin(0));dist=c+joint.min(0)
 k=dist.argmin();pick={}
 for n,p in zip(held[::-1],prev[::-1]):
  pick[n]=keys[k];k=p[k]
 return art,proxies,pick
def deform(img,mat,delta,b):
 # Local warp in collar coordinates. Different correction for the hem vs. upper body.
 shape=img.shape[:2];y,x=np.indices(shape,dtype='float32')
 px=x*mat[0,0]+mat[0,2];py=y*mat[1,1]+mat[1,2]
 lo,hi=(80,121) if b else (67,91)
 w=np.clip((py-lo)/(hi-lo),0,1)
 w=w*w*(3-2*w)
 shift=(1-w)*delta[0]+w*delta[1]
 mx=(x-shift/mat[0,0]).astype('float32')
 # Premultiply to preserve dry brush filaments.
 a=img.astype('float32');a[:,:,:3]*=a[:,:,3,None]/255.
 a=cv.remap(a,mx,y,cv.INTER_LINEAR)
 a[:,:,:3]*=255/np.maximum(1,a[:,:,3,None])
 return np.rint(np.clip(a,0,255)).astype('uint8')
def limb(row):
 n,x,y,z,a,ang=row
 mat=cv.getRotationMatrix2D((0,0),ang,z)
 origin=mat[:,:2]@np.array([60.,20.])+[x,y]
 end=mat[:,:2]@np.array([60.,156.])+[x,y]
 return origin,end
def stamp(row,start,end,ang=None):
 n,x,y,z,a,angle=row
 if ang is None:
  v=end-start;ang=np.degrees(np.arctan2(*v));z=np.linalg.norm(v)/136
 pt=start-cv.getRotationMatrix2D((0,0),ang,z)[:,:2]@np.array([60.,20.])
 return [n,*pt,z,a,ang]
layers=[]
def build(b):
 label='B04_' if b else 'A04_'
 selected=[l for l in v2 if l['name'].startswith(label)]
 collars=[l for l in selected if '_Collar_' in l['name']]
 parts={l['name'][4:]:l for l in selected if l not in collars}
 fixed={k:{p[0]:list(p) for p in l['keys']} for k,l in parts.items()}
 lookup={p[0]:(tp(l),p[4]) for l in collars for p in l['keys']}
 a=min(lookup);z=min(max(lookup),324)
 held=sorted({min(z,max(a,key(n))) for n in range(a,z+1)})
 art,proxies,pick=decide(b,held,{k:lookup[k][0] for k in held})
 m=np.array([measure(proxies[pick[n]],b)[[0,2]] for n in held])
 # Suppress registration kicks by reducing short-period deviation from the path.
 med=np.median(m,0)
 win=np.array([1,3,5,3,1])/13
 sm=np.stack([np.convolve(np.pad(q,2,mode='edge'),win,mode='valid') for q in m.T],axis=1)
 target=.20*m+.36*sm+.44*med
 keep=np.clip((np.array(held)-308)/16,0,1)
 target+=keep[:,None]*(m-target)
 for i,k in enumerate(held):
  t=pick[k];img,mat=art[t]
  delta=np.clip(target[i]-m[i],-6,6)
  # Iteratively resolve nonlinear clipping of wisps by the measuring bands.
  for _ in range(3):
   drawn=deform(img,mat,delta,b)
   measured=measure(proxy(drawn,mat),b)[[0,2]]
   delta=np.clip(delta+(target[i]-measured)*.86,-8,8)
  file=label+'wind_%03d.png'%k
  if not cv.imwrite(str(D/file),drawn):raise OSError(file)
  keys=[]
  for n in range(a,z+1):
   if min(z,max(a,key(n)))!=k:continue
   origin=path(k,b)+(mat[:,2]-[105,60])*s(k,b)
   keys.append([n,*np.round(origin+[0,256],4),round(mat[0,0]*s(k,b),7),lookup[n][1],0])
  layers.append(dict(name=label+'Collar_'+str(keys[0][0]),file='gait3/'+file,z=collars[0]['z'],keys=keys))
 for l in collars:
  rest=[r for r in l['keys'] if r[0]>=325]
  if rest:layers.append(dict(l,name=label+'Collar_'+str(rest[0][0]),keys=rest))
 # Lock stance in world space. Only the elevated foot arc and the flexing knee are softened.
 log=np.loadtxt(S/'stride'/(label[:3]+'.csv'),skiprows=1,delimiter=',')
 joints={(int(r[0]),int(r[1])):r for r in log}
 output=deepcopy(fixed)
 error=[]
 for n in range(a,z+1):
  k=min(z,max(a,key(n)))
  for piece in fixed:
   row=fixed[piece][k].copy();row[0]=n;row[4]=fixed[piece][n][4] if n<233 else row[4]
   output[piece][n]=row
  for j,name in enumerate(['Far_','Near_']):
   f=[name+p for p in ['thigh','shin','heel']]
   thigh,shin,heel=[output[p][n] for p in f]
   hip,knee=limb(thigh);ankle=limb(heel)[0];old=ankle.copy()
   planted,lift=joints[k,j][-2:]
   weight=float(np.clip((324-k)/12,0,1))
   if not planted:ankle[1]+=.25*lift*weight
   center=(hip+ankle)/2
   knee=center+(knee-center)*(1-.23*weight)
   output[f[0]][n]=stamp(thigh,hip,knee)
   output[f[1]][n]=stamp(shin,knee,ankle)
   output[f[2]][n]=stamp(heel,ankle,None,heel[-1]*(1-.32*weight))
   if planted:error.append(np.linalg.norm(limb(output[f[2]][n])[0]-old))
 print(label,'max stance ankle error',max(error))
 for piece,l in parts.items():layers.append(dict(l,keys=list(output[piece].values())))
 print(label,'drawings',len(held),'uncompensated SD',m.std(0),'target',target.std(0))
if __name__=='__main__':
 build(False);build(True)
 (D/'wind.json').write_text(json.dumps(layers),encoding='utf8')

