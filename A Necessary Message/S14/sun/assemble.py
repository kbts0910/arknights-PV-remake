"""Frame and verify the 219-frame camera tilt. The black mask is applied
after the optical effects. Only the penumbra occupies the two outer rows."""
from .player import *
from .irradiance import crop
BORDER=A/'aperture'
def mount():
 st=Stack(D,START,END-1)
 for j,y in enumerate([-132,816]):
  path=save(BORDER/f'Mask_{j}.png',np.zeros((132,1920,3),'uint8'))
  st.still('Gate_'+str(j),path,33+j*.05,x=0,y=y)
 for n,p in grab(range(START,END),False):
  for j,(ay,y0) in enumerate([(130,-2),(948,816)]):
   band=c.resize(p[ay:ay+2],(60,2),interpolation=c.INTER_AREA)
   layer=c.resize(band,(1920,2),interpolation=c.INTER_LINEAR)
   tag=f'Penumbra{j}_{n}'
   st.still(tag,save(BORDER/(tag+'.png'),layer),34+j*.02,n,n,x=0,y=y0)
 st.dump('border.json')
def assemble():
 st=Stack(D,START,END-1)
 for name in ('hills','snow','body','fibre','lamps','sunlit','atmosphere','border'):
  layers=json.loads((D/(name+'.json')).read_text(encoding='utf8'))['layers']
  for row in layers:
   assert (ROOT/row['file']).is_file(),row['file']
   if row.get('mesh')=='valley': assert (ROOT/row['surface']).is_file(),row['surface']
  st.layers.extend(layers)
 st.layers.sort(key=lambda x:x['z'])
 st.dump()
 print('Drawings',len(st.layers),len({row['file'] for row in st.layers}),flush=True)
def check():
 out=[];evidence=[];prev=None
 for n,ref in grab(range(START,END),False):
  built=render(n)
  d=c.absdiff(built,ref)
  x,y=crop(n)
  zone=d[132+y+42:132+y+375,x+56:x+366]
  act=d[132:948]
  if prev is None:step=real=0.
  else:
   step=c.absdiff(built,prev).mean()
   real=c.absdiff(ref,old).mean()
  prev=built;old=ref
  r=[n,d.mean(),act.mean(),zone.mean(),np.percentile(act[::3,::3],[95])[0],step,real]
  out.append(r)
  if n in (4895,4904,4908,4911,4915,4927,4945,4968,4984,4999,5018,5034,5056,5078,5093,5113):
   print(n,np.round(r[1:],3),flush=True)
   pair=np.hstack([ref,built])
   save(S/f'view_{n}.jpg',pair)
   a=fit(pair,.265)
   c.putText(a,str(n),(8,24),0,.59,(126,165,238),1,c.LINE_AA)
   evidence.append(a)
   if len(evidence)==4:
    save(S/f'plate_{n}.jpg',np.vstack(evidence))
    evidence=[]
 np.savetxt(S/'accuracy.csv',np.array(out),fmt='%.6f',delimiter=',',header='frame,full,gate,actor_region,gate95,motion,source_motion')
 stats=np.array(out)
 print('Mean',stats.mean(0),'largest',stats[np.argmax(stats[:,1])],flush=True)
if __name__=='__main__':
 if 'border' in sys.argv:mount()
 elif 'check' in sys.argv:check()
 else:
  if not (D/'border.json').exists():mount()
  assemble()
