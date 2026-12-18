"""Independent cels on the 256:816 aperture. No guide video in playback."""
from pathlib import Path
import sys,json
from functools import lru_cache
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from Studio.layers import Scene,state,draw,textures,c,np,u8
from coat import shot as cape
def load(where):
 return json.loads((D/where).read_text('utf-8-sig'))
from flash import exposure,light_layers
gust=D/'breeze/arcs/layers.json'
wind=D/'breeze/ridge/layers.json'
peak=load('breeze/ridge/layers.json') if wind.is_file() else {'layers':[]}
def stack_early(old):
 layers=apply(exposure(old))+list(light_layers())
 for package in ['frost/layers.json','frost/stone.json','frost/travel/layers.json','breeze/ridge/layers.json']:
  for ob in load(package)['layers']:
   keys=[[n,x,y+256,*k] for n,x,y,*k in ob['keys']]
   layers.append(dict(ob,keys=keys,file=Path(ob['file']).relative_to('S01').as_posix()))
 return layers

ridge=load('breeze/arcs/layers.json') if gust.is_file() else {'layers':[]}
sheets=[load('glaze/cross.json'),load('glaze/layers.json'),load('glaze/cloth.json'),load('glaze/details.json'),ridge]
band=Scene(sheets,origin=256,h=560)
def apply(old,cloth=False):
 out=[]
 cut=dict(ridge.get('remove',{}),**peak.get('remove',{}))
 for ob in old:
  if cloth:a,b=402,445
  elif ob['name'].startswith('B04_') and not ob['name'].startswith('B04_Flurry'):a,b=224,351
  elif ob['name'] in cut:a,b=cut[ob['name']]
  else:
   out.append(ob)
   continue
  k=ob['keys'];start=k[0][0];end=k[-1][0]
  if start>b or end<a:
   out.append(ob)
   continue
  for j,(l,h) in enumerate([(start,a-1),(b+1,end)]):
   if l>h:continue
   seq=sorted(set([l,h]+[row[0] for row in k if l<=row[0]<=h]))
   keys=[[n,*state(k,n)] for n in seq]
   tail='_Reprise' if start<a and j else ''
   out.append(dict(ob,name=ob['name']+tail,keys=keys))
 return out
def trim(old):
 out=[]
 for ob in old:
  ks=ob['keys']
  if ks[-1][0]<352 or ks[0][0]>361:
   out.append(ob)
   continue
  for i,(l,h) in enumerate(((ks[0][0],351),(362,ks[-1][0]))):
   if h<l:continue
   at=sorted(set([l,h]+[s[0] for s in ks if l<=s[0]<=h]))
   keys=[[n,*state(ks,n)] for n in at]
   if max(k[4] for k in keys)<.00001:continue
   out.append(dict(ob,keys=keys))
 return out
def for_blender():
 assert gust.is_file()
 for ob in band.layers:
  keys=[[n,x,y+256,*k] for n,x,y,*k in ob['keys']]
  p=Path(ob['file']).relative_to('S01').as_posix()
  yield dict(ob,file=p,keys=keys)
@lru_cache(3)
def mobile(f,params):
 src=textures.get(f).astype('float32')
 xy=cape.maps(*params[:6])
 src[:,:,:3]*=src[:,:,3:]/255.
 im=c.remap(src,*xy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 im[:,:,:3]*=255./np.maximum(im[:,:,3:],1.)
 return u8(im)
def expose(im,n):
 rows=band.byframe.get(n)
 if not rows:return im
 bg=im.copy()
 for ob,pose in rows:
  if 'wind' in ob:src=mobile(ob['file'],tuple(ob['wind']))
  else:src=textures.get(ob['file'])
  draw(bg,src,pose,256)
 return bg
