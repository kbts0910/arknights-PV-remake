"""Two-exposure vermilion transfer and the pale impression that remains on the paper."""
from .paint import *
from .typeset import stamp
def impression():
 clips=[]
 for n in (1018,1019):
  frame=scan()[n-740]
  b,g,r=[v.astype(np.float32) for v in c.split(frame)]
  stencil=unit((r-b-7)/195.)*unit((g-b-3)/32.)
  # Reject saturated red edges at the crossing and the non-orange part of the dark page.
  stencil*=unit(1.-np.maximum(0.,(r-g)-1.95*(g-b)-17.)*.013)
  coords=np.indices(stencil.shape)
  y,x=coords
  z=unit((r-b-5)/196.)
  weight=unit((g-b)/41.)*unit((r-g)/36.)
  stencil=stencil*.32+z*weight*.68
  stencil=np.roll(stencil,(n-1018)*2,axis=0)
  clips.append(stencil)
 alpha=(clips[0]*.78+clips[1]*.22)
 s=Stack(D,1018,1100)
 def tile(name,rect,poly,tone,f=1018,l=1047):
  x,y,r,t=rect
  ink=alpha[y:t,x:r].copy()
  inside=np.zeros_like(ink)
  c.fillPoly(inside,[np.int32(poly)-np.int32([x,y])],1.)
  ink=unit(ink*1.13)*inside
  ink[ink<.05]=0
  if name.endswith('C'):
   # Preserve only the vertical flourish above the characters. The other warm marks here belong to the ribbon.
   old=read(D/'V_T_Echo.png')[:,:,3].astype(np.float32)/255.
   old[236:,:153]=0;old[237:,245:]=0
   old[237:,:]=old[237:,:]*ease(np.arange(old.shape[0]-237,dtype=np.float32)[:,None],34,10)
   ink[:,118:]=0;ink[:,:65]=0;ink[266:]=0
   taper=ease(np.arange(ink.shape[0],dtype=np.float32)[:,None],78,151)
   ink*=taper*.59+.22
   ink[189:189+old.shape[0],6:6+old.shape[1]]=np.maximum(old,ink[189:189+old.shape[0],6:6+old.shape[1]])
  if name.endswith('B'):ink=unit(ink*1.16)
  # Soft dry-brush underprint, not the coloured part of the strand.
  im=stamp(ink)
  im[:,:,:3]=(15,99,222)
  def keys(a,b,p=1.,extra=0):
   return [[n,x,y-(step(n)-step(1018))*2.506+extra,1,p,0] for n in range(a,b+1)]
  s.track(name+'_Vermilion',im,13.2,keys(f,1019))
  pale=im.copy();pale[:,:,:3]=(233,234,235)
  s.track(name+'_Ash',pale,10.4,keys(1020,l,tone))
  if name.endswith('C'):
   s.track(name+'_Lip',D/(name+'_Ash.png'),10.4,keys(1048,1100,tone,-442))
 tile('V_PrintA',(0,0,828,330),[(0,0),(819,0),(826,152),(789,177),(765,216),(755,197),(727,156),(674,268),(613,209),(492,312),(337,302),(0,310)],.66)
 tile('V_PrintB',(0,292,442,675),[(0,292),(203,297),(249,341),(421,345),(420,505),(396,612),(206,663),(0,669)],.72)
 tile('V_PrintC',(692,160,1220,636),[(765,155),(790,155),(789,310),(806,367),(885,311),(1085,344),(1171,400),(1210,413),(1210,602),(715,631),(704,363),(759,369)],1.)
 s.dump('impressions.json')
if __name__=='__main__':impression()
