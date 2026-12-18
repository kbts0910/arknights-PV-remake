"""Package hand-painted pieces for the standard Studio scene importer."""
from camera import *
def package():
 layers=[]
 for filename in (['body_'+k for k in SHOTS]+['slur','emblem','light']):
  obj=json.loads((D/(filename+'.json')).read_text(encoding='utf8'))
  layers+=obj['layers']
 used=set();names=set()
 for o in layers:
  f=PROJECT/o['file'];k=o['keys']
  assert f.is_file() and f.parent==ART,f
  assert o['name'] not in names,o['name']
  assert k[0][0]>=START and k[-1][0]<=END
  assert all(a[0]<b[0] for a,b in zip(k,k[1:]))
  names.add(o['name']);used.add(f)
 unused=set(ART.glob('*.png'))-used
 if unused:print('non-render references',len(unused))
 z=sorted(layers,key=lambda a:a['z'])
 scene=dict(first=START,last=END,size=SIZE,origin=0,focus={n:float(focus(n)+finalfocus(n)) for n in SPAN if focus(n)+finalfocus(n)>0.},layers=z)
 s=json.dumps(scene,ensure_ascii=False)
 (D/'layers.json').write_text(s,encoding='utf8')
 print('release',len(layers),'layers',len(used),'textures',round(sum(f.stat().st_size for f in used)/1048576.,2),'MiB')
if __name__=='__main__':package()
