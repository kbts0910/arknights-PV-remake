"""Assemble the cel tracks on the global timeline and add a two-row aperture rim."""
from .masks import *
from .light import setup_scene
GATE=A/'gate';GATE.mkdir(exist_ok=True)
def aperture(st):
 st.still('Night',save(GATE/'Black.png',np.full((816,1920,3),9,'uint8')),0)
 for i,y in enumerate([-132,816]):
  st.still('Aperture_'+str(i),save(GATE/f'Bar_{i}.png',np.zeros((132,1920,3),'uint8')),38.+i*.04,x=0,y=y)
 # Tiny penumbra in the filmed border. Two rows of independent measurements
 # per edge are interpolated from a 60 point strip.
 for n,q in grab(range(4811,4895),False):
  for i,(ay,dy) in enumerate([(130,-2),(948,816)]):
   strip=c.resize(q[ay:ay+2],(60,2),interpolation=c.INTER_AREA)
   glow=c.resize(strip,(1920,2),interpolation=c.INTER_LINEAR)
   st.still('Penumbra_'+str(i)+'_'+str(n),save(GATE/f'Rim_{i}_{n}.png',glow),39.+i*.09,n,n,0,dy)
def assemble():
 st=Stack(D,4811,4894)
 aperture(st)
 st.dump('aperture.json')
 names=['clouds','masonry','traveller','light','set_4811','set_4858','bloom']
 for name in names:
  z=json.loads((D/(name+'.json')).read_text(encoding='utf8'))['layers']
  st.layers.extend(z)
 for x in st.layers:
  assert (ROOT/x['file']).is_file(),x['file']
 st.layers.sort(key=lambda p:p['z'])
 st.dump()
 print('Assembled',len(st.layers),flush=True)
def validate():
 sc=Scene([D/'layers.json'],origin=0,h=1080)
 prev=None;ref=None;stats=[];samples=[]
 for n,q in grab(range(4811,4895),False):
  im=sc.render(n)
  e=c.absdiff(im,q)
  vel=c.absdiff(im,prev) if prev is not None else np.zeros_like(im)
  r0=c.absdiff(q,ref) if ref is not None else np.zeros_like(q)
  diff=e[132:948]
  stats.append([n,e.mean(),diff.mean(),np.percentile(diff,[95])[0],vel.mean(),r0.mean(),c.absdiff(vel,r0).mean()])
  if n in (4811,4827,4834,4845,4855,4858,4861,4866,4870,4874,4877,4880,4882,4884,4885,4892):
   print(n,np.round(stats[-1][1:],3),flush=True)
   pair=np.hstack([q,im])
   save(S/f'pair_{n}.jpg',pair)
   samples.append(fit(pair,.28))
  prev=im;ref=q
 for j in range(0,len(samples),4):save(S/f'comparison{1+j//4}.jpg',np.vstack(samples[j:j+4]))
 stats=np.array(stats)
 np.savetxt(S/'proof.csv',stats,delimiter=',',fmt='%.6f',header='frame,full,active,q95,motion,reference,motion_error')
 print('Mean',stats[:,1:].mean(0),'max',stats[np.argmax(stats[:,1])])
if __name__=='__main__':
 if 'audit' not in sys.argv:assemble()
 if 'build' not in sys.argv:validate()
