"""Seven separately timed words with a copper arrival before white ink."""
from fire_scan import *
from Studio.layers import Stack
ROOT_TYPE=D/'type'/'vow'
CROPS=[(512,568),(584,646),(658,704),(719,788),(1158,1216),(1230,1294),(1309,1409)]
WORDS='To Put An End NextTo The Fight'.split()
ONSET=[1821,1826,1831,1840,1848,1857,1863]
COPPER=[
 [(99,130,183),(222,228,245)],
 [(82,143,248)],
 [(99,139,212),(99,139,212),(128,163,231)],
 [(102,133,197)],
 [(81,130,218),(126,165,221)],
 [(105,150,231)],
 [(94,126,208),(196,206,237)]]
Y0=522
def softink(a):
 return unit((a-.026)*1.055)
def word_masks():
 times=[1823,1828,1836,1844,1851,1858,1859,1860,1866,1869,1872,1875,1883,1888,1894]
 samples=[b[522:557,:,0].astype('float32') for n,b in grab(times,False)]
 masks=[]
 for i,(x,x1) in enumerate(CROPS):
  if i<5:
   part=samples[i][:,x:x1]
   if i in [1,2]:floor=c.morphologyEx(part,c.MORPH_OPEN,np.ones((7,7),'uint8'))
   else:floor=8.
   a=softink((part-floor)/(249.-np.minimum(floor,180.)))
  elif i==5:
   # The last T/H/E are crossed by the larger flame. Their undamaged
   # equivalents in TO, FIGHT and END supply the missing strokes below.
   a=unit((np.min([m[:,x:x1] for m in samples[5:]],0)-18.)/226.)
  else:
   b=np.percentile([m[:,x:x1] for m in samples[8:]],13,0).astype('float32')
   b[:,0:4]=8
   a=softink((b-8.)/239.)
  masks.append(a)
 def reuse(i,dx,l,r):
  key=CROPS[5][0]-CROPS[i][0]-dx
  warped=c.warpAffine(masks[i],np.float32([[1,0,-key],[0,1,0]]),(64,35),flags=c.INTER_LINEAR)
  masks[5][:,l:r]=warped[:,l:r]
 reuse(0,719.6,0,21)
 reuse(6,-117.,21,41)
 reuse(3,547.3,41,58)
 masks[5][:,58:]=0
 for i,a in enumerate(masks):
  a[:2]=0;a[34:]=0
  if i==6:
   a[:,:22]=unit((a[:,:22]-.108)*1.16)
   a[20:29,11:22]=0
   a[:,0:4]=0
   a[5:28,4:6]=np.minimum(a[5:28,4:6],.1)
  if i==2:
   a[:,:4]=0;a[:,41:]=0
   a[:,22:]=unit((a[:,22:]-.085)*1.1)
 return masks
def render_vow():
 masks=word_masks()
 st=Stack(ROOT_TYPE,A,B,0,(1920,1080))
 for j,(label,m) in enumerate(zip(WORDS,masks)):
  x=CROPS[j][0];a=ONSET[j]
  for i,color in enumerate([*COPPER[j],(247,250,252)]):
   n=a+i
   suffix='Gold'+str(i) if i<len(COPPER[j]) else 'Chalk'
   ink=np.empty((*m.shape,4),'uint8')
   ink[:,:,:3]=color
   ink[:,:,3]=u8(255*m)
   st.still('Vow'+label+suffix,ink,216+j,n,n if i<len(COPPER[j]) else B,x,Y0)
 st.dump('words.json')
 save(R/'WhiteInk.jpg',fit(u8(255*np.hstack(masks)),3.1))
if __name__=='__main__':render_vow()
