from forge import *
from composite import tex
new=json.loads((D/'layers.json').read_text())
old=[rocks,sword]
def draw(layers,n):
 out=np.full((560,960,3),224,np.uint8)
 for l in sorted(layers,key=lambda l:l['z']):
  if not l['keys'][0][0]<=n<=l['keys'][-1][0]:continue
  x,y,s,a=pose(l,n)
  if a<1e-4:continue
  im=tex(l['file'])
  x-=960;y-=256
  h,w=im.shape[:2]
  x0,y0=max(0,int(x)),max(0,int(y))
  x1,y1=min(960,int(x+w*s+1)),min(560,int(y+h*s+1))
  if x1<=x0 or y1<=y0:continue
  roi=out[y0:y1,x0:x1]
  mat=np.array([[s,0,x-x0],[0,s,y-y0]])
  patch=c.warpAffine(im,mat,(x1-x0,y1-y0),flags=c.INTER_LINEAR)
  m=patch[:,:,3].astype('float32')*float(a/255.)
  c.blendLinear(c.cvtColor(patch,c.COLOR_BGRA2BGR),roi,m,1-m,roi)
 return out
data=[];changes=[];rest=[];rows=[];prev=None
for i,f in readframes(231,326):
 ref=f[:,960:]
 oldp=draw(old,i)
 newp=draw(new,i)
 mask=c.dilate((gray(oldp)<205).astype(np.uint8),np.ones((13,13),np.uint8))
 if i>=237:
  data.append([c.mean(c.absdiff(gray(ref),gray(v)),mask)[0] for v in (oldp,newp)])
  if prev is not None:
   row=[c.mean(c.absdiff(gray(a),gray(b)),mask)[0] for a,b in zip([ref,oldp,newp],prev)]
   (changes if i in CUES else rest).append(row)
 prev=(ref,oldp,newp)
 if i in [241,260,278,291,294,303,316,322]:
  row=np.hstack([f[:,500:920] for f in prev])
  rows.append(c.resize(row,(840,373),interpolation=c.INTER_AREA))
 if i>=325: print('325 residual',c.absdiff(oldp,newp).max())
print('MAE',np.mean(data,0),'exposure',np.mean(changes,0),'held',np.mean(rest,0))
c.imwrite(str(D/'compare.jpg'),np.vstack(rows),[1,84])
