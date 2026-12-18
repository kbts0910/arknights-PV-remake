"""The blue dawn and warm optical flash wash over the static landscape."""
from palette import *
A=D/'halo'
def sampling():
 # Restrict sampling to the light field. Neither the moving figures nor the
 # standards or wind lines are allowed in the atmospheric exposure.
 probe=np.ones((816,1920),np.float32)
 probe[284:531,38:385]=0
 probe[213:605,888:1252]=0
 probe[436:507,390:694]=0
 probe[348:481,390:486]=0
 probe[514:729,109:388]=0
 return probe

def measure(field,mask):
 # Interpolate the missing samples on an 80 by 48 pixel light grid.
 wt=c.resize(mask,(24,17),interpolation=c.INTER_AREA)
 rgb=c.resize(field.astype('float32')*mask[:,:,None],(24,17),interpolation=c.INTER_AREA)
 rgb/=np.maximum(.002,wt[:,:,None])
 for y,m in enumerate(wt):
  useful=np.where(m>.21)[0]
  for i in range(3):
   rgb[y,:,i]=np.interp(np.arange(24),useful,rgb[y,useful,i])
 return rgb

def glaze(before,after):
 # Derive a straight alpha pigment whose optical density can be adjusted
 # independently of the camera focus. Use separate gains for each colour.
 delta=after-before
 soft=blur(delta,.74)
 base=blur(before,.65)
 weight=np.maximum(0.,soft)/np.maximum(8.,255.-base)+np.maximum(0.,-soft)/np.maximum(8.,base)
 a=np.max(weight,axis=2)
 a=unit(np.maximum(a,0.015)*1.027)
 colour=u8(base+soft/a[:,:,None])
 p=np.dstack([colour,u8(a*255)])
 # Subdivide in premultiplied space to preserve colour on the transparent edges.
 premult=np.dstack([colour.astype('float32')*a[:,:,None],a*255])
 small=c.resize(premult,(240,102),interpolation=c.INTER_CUBIC)
 out=np.dstack([u8(small[:,:,:3]*255./np.maximum(.5,small[:,:,3:])),u8(small[:,:,3])])
 return c.copyMakeBorder(out,1,1,1,1,c.BORDER_REPLICATE)

def paint():
 st=stack(A,FAR,LAST)
 refs=Scene([D/'plains/layers.json'])
 mask=sampling()
 ids=[n for n in range(FAR,2640) if hold(n)==n]+[2644,2650,2661,2670,2680]
 for j,(n,b) in enumerate(active(ids)):
  field=refs.render(n)
  t=measure(b,mask)
  u=measure(field,mask)
  stop=ids[j+1]-1 if j+1<len(ids) else LAST
  img=glaze(u,t)
  st.still('SkyFlash_'+str(n),img,184,n,stop,-4.5,127.5,1.,8.)
  print(n,'until',stop,'mean BGR offsets',np.round((t-u).mean((0,1)),2),'alpha',round(img[:,:,3].mean(),1),flush=True)
 st.dump()
if __name__=='__main__':paint()
