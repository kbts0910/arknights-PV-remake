"""Assemble the timed stack and refocus the burial ground under the type."""
from stage import *
from math import ceil
from hashlib import sha1
from collections import Counter
MANIFESTS=['background','markers','banner','snow','wire','verse','ground','flourish']
# Radius is measured from the spear edge. It increases on each exposure, then
# holds for the last two display frames. Type and snow have separate optics.
DEPTH=[(FIRST,1211,0.),(1212,1214,1.07),(1215,1215,1.85),(1216,1216,2.8),
       (1217,1217,3.92),(1218,1218,5.55),(1219,1219,7.46),(1220,1221,9.76)]
def subkeys(keys,left,right):
 ts=sorted(set([left,right]+[k[0] for k in keys if left<k[0]<right]))
 return [[n,*state(keys,n)] for n in ts]
def diffusion(src,sigma):
 # Work on each individual object in premultiplied alpha. The enlarged margin
 # is necessary for the moving silhouette at the transition.
 step=max(1,min(7,round(sigma*.79)))
 if src.shape[2]==3:
  img=src.astype('float32')
  pad=0
  border=c.BORDER_REPLICATE
 else:
  img=src.astype('float32')
  img[:,:,:3]*=img[:,:,3:]/255.
  pad=ceil(3.7*sigma)
  border=c.BORDER_CONSTANT
 h,w=src.shape[:2]
 img=c.copyMakeBorder(img,pad,pad+(-(h+2*pad))%step,pad,pad+(-(w+2*pad))%step,border)
 if step>1:img=c.resize(img,(img.shape[1]//step,img.shape[0]//step),interpolation=c.INTER_AREA)
 out=c.GaussianBlur(img,(0,0),max(.42,sigma/step-.09))
 if out.shape[2]==4:
  out[:,:,:3]*=255./np.maximum(out[:,:,3:],.1)
 return u8(out),pad,step
def focus(obj):
 if obj['z']>=52. or obj['keys'][-1][0]<1212:
  yield obj;return
 keys=obj['keys']
 src=read(ROOT/obj['file'])
 for first,last,sigma in DEPTH:
  a=max(keys[0][0],first);b=min(keys[-1][0],last)
  if a>b:continue
  part=subkeys(keys,a,b)
  if sigma<.3:
   yield {**obj,'keys':part}
   continue
  name=obj['name']+'_D'+str(first)
  path=D/'focus'/(name+'.png')
  img,pad,step=diffusion(src,sigma)
  save(path,img)
  for k in part:
   assert not k[5]
   k[1]=round(k[1]-k[3]*pad,5)
   k[2]=round(k[2]-k[3]*pad,5)
   k[3]=round(k[3]*step,6)
  yield {**obj,'name':name,'file':path.relative_to(ROOT).as_posix(),'keys':part}
def assemble(dest='draft.json'):
 objs=[]
 for scene in MANIFESTS:
  assets=json.loads((D/(scene+'.json')).read_text('utf8'))['layers']
  for asset in assets:objs.extend(focus(asset))
  print(scene,len(assets),flush=True)
 assert all(k==1 for k in Counter(o['name'] for o in objs).values())
 for o in objs:
  assert (ROOT/o['file']).is_file()
  times=[row[0] for row in o['keys']]
  assert times==sorted(set(times))
  assert min(times)>=FIRST and max(times)<=LAST
  assert all(0<=p[4]<=1 and p[3]>0 for p in o['keys'])
 report=dict(layers=objs,first=FIRST,last=LAST,canvas=[1920,816],top=132)
 (D/dest).write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
 print(len(objs),'tracks in',dest)
if __name__=='__main__':assemble('layers.json' if '--final' in sys.argv else 'draft.json')
