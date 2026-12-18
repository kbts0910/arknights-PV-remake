"""Extend the final F499 sleeve hold across F500 and F501, leaving sky and hair separate.
Run this after S02/cape/build.py or after changing the S01 cuff.
"""
from Studio.layers import *
D=ROOT/'S01'
sys.path.insert(0,str(D))
import inserts,composite
from coat import shot
def carry():
 f=ROOT/'S02/cape/layers.json'
 data=json.loads(f.read_text('utf-8-sig'))
 sub=Stack(f.parent/'art',500,501,256,(1920,560))
 for op,z,k in [('sky',4,'accents/Sky_499'),('coat',10,'../glaze/Right_496')]:
  im=shot.get(k)
  if op=='coat':im=inserts.mobile('S01/glaze/Right_496.png',tuple([499,*shot.POSE[-1][1:5],0]))
  sub.still('carry9_'+op,im,z,x=1060 if op=='sky' else 0)
 for ob,p in inserts.band.byframe[499]:
  im=inserts.mobile(ob['file'],tuple(ob['wind'])) if 'wind' in ob else textures.get(ob['file'])
  sub.still('carry9_'+ob['name'],im,ob['z']-26,x=p[0],y=p[1])
 old=data['layers']
 data['layers']=[o for o in old if o['name'] not in ('carry_coat_500','carry_sky_500','carry_tree_500') and not o['name'].startswith('carry9_')]+sub.layers
 scene=Scene([data],origin=256,h=560)
 last=composite.roll(499)
 for n in [500,501]:
  im=scene.render(n)
  diff=c.absdiff(im,last)
  print(n,len(scene.byframe[n]),diff.mean(),diff.max(),np.percentile(diff,99.99))
  assert diff.mean()<1.5
 target=f.with_suffix('.next')
 target.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
 target.replace(f)
if __name__=='__main__':carry()
