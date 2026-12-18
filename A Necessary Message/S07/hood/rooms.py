"""Inspection sheets for moving cuts, independent of editorial footage."""
from assembly import *

def drawings():
 ls=load(D/'scenery.json')
 body=[z for z in ls if z['file'].startswith('S07/hood/turn/')]
 field=[z for z in ls if '/meadow/' in z['file']]
 head=('Crown','Crest','RearCrest','WindRight','TipLeft','Temple','BrowLash','Face','Neck','PaleLock')
 alpha=Scene([dict(layers=body)],bg=28)
 meadow=Scene([dict(layers=field)])
 bgr={'Crest':(224,163,58),'RearCrest':(229,125,54),'TipLeft':(123,129,204),
      'WindRight':(49,176,198),'PaleLock':(114,119,238),'Crown':(144,188,195),
      'Face':(153,187,213),'Temple':(133,188,213),'BrowLash':(66,145,203),
      'Neck':(156,107,186),'HighCollar':(113,173,91),'Mantle':(61,62,145),
      'Yoke':(47,82,173),'Sleeve':(134,99,140),'FarSleeve':(147,116,103),
      'StormFlap':(125,113,57),'SnowSpark':(255,255,255)}
 from Studio.layers import textures,draw
 def tag(dst,o,p,n):
  name=o['name'].split('_')[0]
  tile=textures.get(o['file']).copy()
  tile[:,:,:3]=u8(.15*tile[:,:,:3]+.85*np.float32(bgr[name]))
  draw(dst,tile,p)
  return True
 def label(tile,n):
  c.putText(tile,str(n),(6,19),0,.56,(48,113,218),1,c.LINE_AA)
  return tile
 ids=[2482,2496,2524,2553,2569,2575,2578,2581,2583,2586,2593,2598]
 maps=[label(fit(alpha.render(n,tag)[:,420:1634],.41),n) for n in ids]
 save(R/'Tailor.jpg',np.vstack([np.hstack(maps[i:i+3]) for i in range(0,len(maps),3)]))
 ids=[2482,2524,2566,2577,2586,2593]
 heads=Scene([dict(layers=[v for v in body if v['name'].split('_')[0] in head])],bg=56)
 row=[label(fit(heads.render(n)[:551,470:1430],.78),n) for n in ids]
 save(R/'Hair.jpg',np.vstack([np.hstack(row[i:i+2]) for i in range(0,len(row),2)]))
 bg=[label(fit(meadow.render(n),.62),n) for n in [2482,2524,2586]]
 save(R/'Meadow.jpg',np.vstack(bg))
 field=Scene([dict(layers=[l for l in ls if '/plains/' in l['file'] or '/halo/' in l['file']])])
 out=[label(fit(field.render(n),.63),n) for n in [2603,2625,2682]]
 save(R/'Plains.jpg',np.vstack(out))
def sweeps():
 sc=Scene([D/'layers.json'])
 rows=[]
 for n,ref in active([2576,2577,2578,2579,2580,2581,2582,2583,2584,2596,2597,2598]):
  img=sc.render(n)
  region=np.s_[270:534,580:944] if n<2594 else np.s_[542:806,600:964]
  v=np.hstack([ref[region],img[region]])
  c.putText(v,str(n),(4,22),0,.59,(43,117,181),1,c.LINE_AA)
  rows.append(v)
 save(R/'Sweep.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]))
if __name__=='__main__':
 drawings()
 sweeps()
