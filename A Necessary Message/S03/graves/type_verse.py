"""Authored ink contours and timed lyric fragments, 25 fps."""
from lyric_fit import *
from type_ground import rgba,polygon
from Studio.layers import Stack,Scene
exposure=np.loadtxt(R/'text.csv',delimiter=',')
inkmove=np.loadtxt(R/'anchors.csv',delimiter=',')[:,67:70]
def coord(n,name):
 return exposure[n-1112,1:].reshape(-1,4)[list(boxes).index(name)]
def slide(n):
 # The complete graphics jump vertically twice on the beat. The camera behind
 # them keeps its original motion, including during the second jump.
 if n<=1188:return coord(max(n,1112),'Verse')[1]+max(0,1112-n)
 if n<=1193:return -480.-(n-1189)
 return -565.4-(n-1194)*.962
def ink_xy(n):
 k=min(max(n,1115),1188)
 x,y,score=inkmove[k-1115]
 return x,slide(n)+y-slide(k)

def crack(frames):
 # Reconstruct the dark fissures before the lyric overlay. A support mask
 # removes fence wire, solitary flakes and the passing snow banks.
 samples=[]
 for n in [1124,1127,1133,1136,1140,1147,1154,1160,1173,1184]:
  x,y=ink_xy(n)
  v=frames[n][:,:670,1]
  s=c.warpAffine(v,np.float32([[1,0,-x],[0,1,-y]]),(655,639),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  l=s.astype('float32')
  base=c.GaussianBlur(c.dilate(np.minimum(l,61.),np.ones((15,15),'uint8')),(13,13),2.5)
  a=unit((base-l-3.)/np.maximum(base-5.,19.))*unit((41.-l)/10.)
  samples.append(a)
 support=np.median(np.array(samples),axis=0)
 mask=polygon(support.shape,[(0,175),(38,114),(121,85),(130,63),(275,81),(271,135),(302,143),(367,70),(478,89),(487,176),(446,211),(466,229),(564,240),(611,287),(644,320),(635,367),(609,369),(613,439),(566,443),(533,497),(477,546),(450,543),(430,537),(429,593),(411,606),(382,605),(345,583),(310,564),(252,575),(238,508),(187,532),(161,580),(109,575),(33,583),(0,591)])
 # The body of the central crack is nearly pure carbon. Tiny islands retain
 # the pressure in the clearest drawing instead of averaging away their grain.
 raw=samples[0]
 a=unit((raw*.79+support*.47-.025))*unit((support-.017)/.19)
 a=np.maximum(a,unit((raw-.48)/.52)*.32)
 a*=mask*.952
 return rgba(a,(5,2,3))
def pigment(im):
 L=im[:,:,1].astype('float32')
 bg=c.morphologyEx(np.minimum(65.,L),c.MORPH_OPEN,np.ones((11,11),'uint8'))
 bg=np.clip(c.GaussianBlur(bg,(9,9),2.),19,59)
 return unit((L-bg-2.)/(247.-bg))*unit((L-62.)/19.)

starts={'Verse':1097,'Hope':1117,'Is':1122,'Falling':1138,'Like':1156,'Dust':1162}
def word_asset(name,frames):
 x,y,r,b=boxes[name]
 ref=pigment(frames[1186][y:b,x:r])
 aims=[]
 for n in [1144,1149,1158,1167,1176,1181,1184,1187]:
  dx,dy,score,val=coord(n,name)
  if score<.54 or val<109:continue
  tx,ty=x+round(dx),y+round(dy)
  target=pigment(frames[n][ty:ty+b-y,tx:tx+r-x])
  aims.append(target*min(1.25,165./val))
 if aims and name in ('Hope','Falling','Is'):
  candidates=np.array(aims)
  alt=np.percentile(candidates,74,axis=0)
  ref=np.maximum(ref,unit(alt*.945))
 if name=='Hope':
  ref[:10]=0
 if name=='Is':
  ref[:,72:]=0
 if name=='Verse':
  ref[:7]=0
 if name=='Dust':
  ref[:,391:]*=unit((403.-np.arange(391,ref.shape[1]))/11.)
  ref[94:]*=unit((101.-np.arange(94,ref.shape[0]))/7.)[:,None]
 if name in ['Like','Dust']:ref=unit(ref*1.095)
 return rgba(ref,(251,248,247))
def timing(n,name):
 if name=='Verse':return 0,slide(n),1.
 begin=starts[name]
 idx=list(boxes).index(name)
 k=min(1188,n)
 q=exposure[:,1:].reshape(-1,len(boxes),4)[:,idx]
 peaks=np.where((q[:,2]>.215)&(q[:,3]>5)&(exposure[:,0]>=begin))[0]
 tim=exposure[peaks,0]
 shift=lambda j:np.interp(k,tim,q[peaks,j])
 dx,dy=shift(0),shift(1)
 B=np.interp(k,np.r_[begin,tim],np.r_[0.,q[peaks,3]])
 if name=='Hope' and k<tim[0]:dx+=4.3*(tim[0]-k)
 if name=='Like' and k<tim[0]:dx+=2.2*(tim[0]-k)
 if name in ('Like','Hope'):dy=slide(n)
 if name=='Dust' and n>1188:dy=slide(n)+.9+(n-1189)*.097
 if name=='Falling' and k<tim[0]:dy-=4.2*(tim[0]-k)
 if name=='Is' and k<tim[0]:dy=28.
 m=151 if name=='Like' else 145 if name=='Dust' else 166
 alpha=unit((B+6.)/(m+6.))
 if n>1188:
  alpha=unit(alpha+(n-1188)*.009)
  if name=='Like':dx=np.interp(n,[1189,1197,1204,1221],[-2.3,-6.5,-7,-7])
 return dx,dy,alpha
def build():
 ids=[1124,1127,1133,1136,1140,1147,1154,1160,1173,1184,1144,1149,1158,1167,1176,1181,1184,1186,1187]
 frames={n:a[:,:880].copy() for n,a in source(ids)}
 st=Stack(D,1097,1221)
 st.track('BrokenInk',crack(frames),116.,[[n,*ink_xy(n),1.,1.,0.] for n in range(1097,1195)])
 for name,(x,y,r,b) in boxes.items():
  image=word_asset(name,frames)
  first=starts[name]
  last=1221 if name in ('Like','Dust') else 1188
  keys=[]
  for n in range(first,last+1):
   dx,dy,alpha=timing(n,name)
   keys.append([n,x+dx,y+dy,1.,alpha,0.])
  st.track('Verse'+name,image,117 if name=='Verse' else 110.+.05*list(boxes).index(name),keys)
 st.dump('verse.json')
 sample=Scene([D/'verse.json'],bg=49)
 rows=[]
 for n,a in source([1124,1139,1149,1160,1172,1186,1189,1194]):
  h=654 if n<1189 else 133
  comp=sample.render(n)
  tile=fit(np.hstack([a[:h,:762],comp[:h,:762]]),.58)
  c.putText(tile,str(n),(8,22),0,.55,(10,216,245),1,c.LINE_AA)
  rows.append(tile)
 for i,k in enumerate([0,3]):
  save(R/f'verse{i}.jpg',np.vstack(rows[k:(3 if k==0 else 8)]))
if __name__=='__main__':build()
