"""Develop the last nine exposures on the terrain itself. The lookup curves
act on each painting independently, preserving the fine cloud and shale edges
that would otherwise disappear under a nearly opaque veil."""
from .lamps import *
def grade():
 st=Stack(D,START,END-1)
 pulses=[.09,.187,.287,.394,.505,.637,.745,.89,1.]
 u=np.arange(256)
 curve=np.stack([np.interp(u,[0,36,63,88,138,190,225,255],k) for k in
    ([0,46,80,106,167,213,240,251],[0,55,92,128,187,231,244,249],[0,61,102,148,199,232,246,249])],-1)
 for filename in ['hills','snow']:
  for o in json.loads((D/(filename+'.json')).read_text())['layers']:
   if o['name'] in ('Corona','Fireball','Crystals'):continue
   im=read(ROOT/o['file'])
   rgb=im[:,:,:3]
   q=np.stack([curve[rgb[:,:,i],i] for i in range(3)],axis=2).astype('float32')
   # Selective burnishing on the rock veins, softer on the cloud tops.
   r=1.16 if o['name']=='Cloud' else .86
   detail=q-c.GaussianBlur(q,(0,0),1.85)
   q+=np.clip(detail*r,-14.,14.)
   if o['relief']=='Snow':q=rgb+(q-rgb)*.72
   img=np.dstack((u8(q),im[:,:,3]))
   tag='Sunlit_'+o['name']
   keys=[[n,0.,0.,1.,a,0.] for n,a in enumerate(pulses,5105)]
   meta={k:o[k] for k in ('surface','mesh','source_xy','relief') if k in o}
   st.track(tag,save(FX/(tag+'.png'),img),o['z']+.014,keys,base=o['name'],**meta)
 st.dump('sunlit.json')
if __name__=='__main__':grade()
