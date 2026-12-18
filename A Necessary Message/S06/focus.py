"""A temporary pull of focus on the painting behind the shoes.
Bake the optically developed backdrop only. Leave the geometry and ink intact.
The main compositor applies this lens directly and does not use this stack."""
from Studio.layers import Stack,ROOT,read,save,c,np,json
from S06.mural.player import render
D=ROOT/'S06';W=D/'steps/wash'
def build():
 s=Stack(D/'pull',2404,2415)
 for n in range(2404,2416):
  # Restrict the raster to any part of the wall that can still be seen.
  item=next(o for o in json.loads((W/'layers.json').read_text())['layers'] if o['name']=='Night_'+str(n))
  h=read(ROOT/item['file'])
  y=int(item['keys'][0][2]+124)
  limit=y+int(c.boundingRect((h[:,:,3]<253).astype(np.uint8))[3])+12
  shrink=(1 if n==2404 else 2 if n<2408 else 4)
  limit=min(816,shrink*int(np.ceil(limit/shrink)))
  picture=render(n)[132:132+limit]
  if shrink>1:picture=c.resize(picture,(1920//shrink,limit//shrink),interpolation=c.INTER_AREA)
  s.still(f'Background_{n}',picture,21.83,n,n,s=shrink)
  print(n,limit,picture.shape,flush=True)
 s.dump()
if __name__=='__main__':build()
