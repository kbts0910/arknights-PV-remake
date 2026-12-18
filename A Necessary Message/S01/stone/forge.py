"""Create a reusable dry-brush library from selected detail samples.
All brushwork is placed in existing object coordinates; never deforms the camera.
Run from S01 via python -B stone/forge.py. Requires unmodified v2 tracks.
"""
from common import *
from functools import lru_cache
c.setNumThreads(3)
CUES=[222,224,227,231,234,237,240,243,246,249,252,256,259,262,265,268,271,274,277,281,284,287,290,294,296,299,302,306,309,312,315,319,321,324,325]
# reference times assigned to independent brush-tip libraries
ZONES=[
 ('Rubble',rocks,(92,396,575,576),[241,250,260,266,278,286,309,316]),
 ('Fissure',rocks,(394,309,790,576),[241,247,260,266,272,278,286,291,303,316]),
 ('Obelisk',rocks,(695,0,938,363),[241,250,266,278,286,291,294,297,309,316]),
 ('Ledge',rocks,(693,257,945,576),[241,247,260,272,278,286,291,303,316]),
 ('Hilt',sword,(0,0,170,193),[247,260,266,272,278,286,291,303,309,316,322]),
 ('Blade',sword,(12,142,154,390),[247,260,266,272,278,286,291,303,309,316]),
]
# Strong calligraphic sweeps are reserved for the measured wind hits.
SPECIAL={250,260,278,291,294,297,303}
HITS={249:250,259:260,277:278,290:291,294:294,296:297,302:303}
SNAPS={n for _,_,_,samples in ZONES for n in samples}
art={l['name']:rgba(l) for l in (rocks,sword)}
def gray(img):return c.cvtColor(np.uint8(img[:,:,:3]),c.COLOR_BGR2GRAY)
def crop(im,box):
 l,t,r,b=box
 return im[t:b,l:r]
def blur(x,s):
 return c.GaussianBlur(x,(0,0),s)
def clamp(q):
 return np.minimum(1,np.maximum(0,q))
def ink(l,box,name):
 im=art[l['name']]
 mask=im[:,:,3].astype('float32')/255.
 mask=c.dilate(np.uint8(mask*255),c.getStructuringElement(c.MORPH_ELLIPSE,(21,21))).astype('float32')/255.
 mask=blur(mask,5)
 mask=crop(mask,box)
 yy,xx=np.mgrid[box[1]:box[3],box[0]:box[2]].astype(np.float32)
 jitter=6*np.sin(yy*.092+xx*.046)+3*np.cos(xx*.68-yy*.25)+2*np.sin(yy*.82)
 # Ragged overlap between distinct strokes, changing in opposite directions.
 if name=='Rubble':
  gate=clamp((559-xx+jitter)/119)*clamp((yy+xx*.20-539+jitter)/16)
 elif name=='Fissure':
  gate=clamp((xx-404-jitter)/89)*clamp((781-xx+jitter)/65)*clamp((yy+xx*.38-598+jitter)/25)
 elif name=='Obelisk':
  gate=clamp((359-yy+jitter)/49)*clamp((932-xx)/18)
 elif name=='Ledge':
  gate=clamp((xx-704-jitter)/49)*clamp((yy-263-jitter)/57)*clamp((928-xx)/23)
 elif name=='Hilt':
  gate=clamp((190-yy+jitter)/35)
 else:
  gate=clamp((yy-143-jitter)/31)*clamp((378-yy+jitter)/19)
 return mask*gate,gate
def brush(name,l,box,frame,idx):
 mask,gate=ink(l,box,name)
 ref=crop(art[l['name']],box)
 # Match against the locally painted paper to extract both lifted and dark strokes.
 a=ref[:,:,3:4].astype('float32')/255
 base=ref[:,:,:3]*a+224*(1-a)
 G=gray(frame).astype('float32')
 delta=np.abs(G-gray(base))
 edge=np.abs(G-blur(G,1.9))
 narrow=clamp((edge-1.5)/15)
 marks=clamp((blur(delta,2.3)-2)/15)
 active=mask*(.26+.32*narrow+.44*marks)
 active=np.maximum(active,mask*clamp((delta-3)/23))
 if idx in SPECIAL and name in ('Hilt','Obelisk','Fissure','Rubble'):
  # Allow dry outer tips to break the silhouette only on wind accents.
  active=np.maximum(active,gate*clamp((211-G)/19)*clamp((delta-8)/24))
 # Disallow any bleed from the former sword into the cliff body.
 if name=='Ledge':active[:,-29:]=0
 if name in ('Blade','Hilt'):
  # A few cels run past the camera's right edge.
  x,y,s,_=pose(l,idx)
  active*=clamp((1919-x-s*np.arange(box[0],box[2],dtype=np.float32))/6)[None,:]
 # Keep the slow tonal modeling while borrowing the rough contour and dry fibers.
 diff=frame.astype('float32')-base
 fibers=diff-blur(diff,4.0)
 rgb=np.clip(base+diff*.956+fibers*.125,0,255)
 alpha=np.uint8(np.round(clamp(active*1.08)*255))
 rgb[alpha==0]=0
 return np.dstack([np.uint8(rgb),alpha])
def feature(im):
 # Local contrast and pooled pigments guide selection, independent of global position.
 return c.resize(gray(im),None,fx=.19,fy=.19,interpolation=c.INTER_AREA).astype('float32')
def extract():
 samples={name:{} for name,*_ in ZONES}
 observations={name:{} for name,*_ in ZONES}
 for n,frame in readframes(222,325):
  k=max(t for t in CUES if t<=n)
  if n not in SNAPS and n!=min(324,k+1):continue
  shapes={l['name']:stab(frame,l,n) for l in (rocks,sword)}
  for name,l,box,candidates in ZONES:
   patch=crop(shapes[l['name']],box)
   if n in candidates:
    samples[name][n]=brush(name,l,box,patch,n)
   if n==min(324,k+1):observations[name][k]=feature(patch)
 return samples,observations
def pool(name,box,l,samples,obs,order):
 ref=crop(art[l['name']],box)
 alpha=ref[:,:,3:4].astype('float32')/255
 bg=ref[:,:,:3]*alpha+224*(1-alpha)
 baseline=feature(bg)
 bank={}
 for n,spr in samples.items():
  m=spr[:,:,3:4].astype('float32')/255
  bank[n]=feature(bg+(spr[:,:,:3]-bg)*m)-baseline
 weights={n:{} for n in bank}
 recent=[]
 for cue in CUES[:-1]:
  gain=np.interp(cue,[222,231,234,240,319,321,324],[0,.56,.81,.93,.93,.83,.46])
  E=obs[cue]-baseline
  hit=HITS.get(cue)
  def cost(n):
   diff=E-gain*bank[n]
   err=float(np.mean(np.sqrt(diff*diff+16)))
   return err+(2.5 if n in recent[-1:] else .46 if n in recent[-4:] else 0)+.0008*abs(n-cue)
  ids=[i for i in bank if i not in SPECIAL or i==hit]
  chosen=min(ids,key=cost)
  if hit in bank and name in ('Hilt','Obelisk','Fissure','Rubble'):chosen=hit
  recent.append(chosen)
  weights[chosen][cue]=float(gain)
 out=[]
 for n,keys in weights.items():
  if not keys:continue
  filename=name+'_'+str(n)+'.png'
  assert c.imwrite(str(D/filename),samples[n])
  rows={}
  for k,t in zip(CUES,CUES[1:]):
   if k not in keys:continue
   for i in [k-1,k,t-1,t]:
    if i<222 or i>324:continue
    x,y,s,a=pose(l,i)
    a*=keys.get(max(j for j in CUES if j<=i),0)
    rows[i]=[i,round(x+box[0]*s,4),round(y+box[1]*s,4),round(s,7),round(a,4)]
  out.append(dict(name=l['name']+'_'+name+'_'+str(n),z=l['z']+.05+.02*order,file='stone/'+filename,keys=[rows[i] for i in sorted(rows)]))
 print(name,recent,flush=True)
 return out
def lock(l):
 rows=[]
 old=np.array(l['keys'])
 for k,t in zip(CUES,CUES[1:]):
  if t<=old[0,0] or k>old[-1,0]:continue
  x,y,s,a=pose(l,(k+t-1)//2)
  for i in sorted(set([k,t-1])):
   if i<old[0,0] or i>old[-1,0]:continue
   a=pose(l,i)[-1]
   rows.append([i,*[round(float(v),7) for v in (x,y,s,a)]])
 if old[-1,0]>=325:
  rows.append([325,*pose(l,325)])
  rows.extend(row for row in l['keys'] if row[0]>325)
 return {**l,'keys':rows}
def run():
 entries=[rocks,sword]
 samples,observations=extract()
 for j,(name,l,box,candidates) in enumerate(ZONES):
  entries+=pool(name,box,l,samples[name],observations[name],j)
 (D/'layers.json').write_text(json.dumps([lock(l) for l in entries],indent=1))
 print(len(entries),'tracks')
if __name__=='__main__':run()

