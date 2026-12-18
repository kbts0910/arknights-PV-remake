"""Amber overprint, dark travelling words and the late downward ink runs."""
from letterpress import *
A=D/'bleed'
HOT={3175:(781,1300),3176:(698,1296),3177:(651,1287),3178:(625,1286),3179:(616,1281),3180:(610,1272),3181:(607,1252),3182:(604,1201),3183:(601,1162),3184:(600,1144)}
def limits(n):
 # A bound above each terminal lick. The actual lower contour is picked
 # by continuity with the printed letter, including open gaps between runs.
 return int(np.interp(n,[3175,3194,3206,3225,3234,3240,3245,3250,3255,3260,3263,3264,3265,3266,3267,3268,3282],[103,103,119,129,149,158,174,185,219,255,309,325,357,383,417,468,469]))
def wash(q,u,body,n,x):
 # A narrow grey halftone follows the pooling ink, not the surrounding
 # paper. Suppress isolated pieces of white highlights on the letter.
 b,g,r=c.split(q.astype('float32'))
 fg=u.astype('float32')
 d=q.astype('float32')-fg
 dev=np.max(np.abs(d),axis=2)
 pressure=(g<55)&(b<83)&(r<59)
 grain=(g>102)&(g<169)&(np.abs(g-r-13)<18)&(np.abs(b-g-7)<22)
 core=((grain&(dev>19))|(pressure&(dev>10)))
 density=c.blur(core.astype('float32'),(9,9))
 v=np.uint8(density>.117)
 v=c.morphologyEx(v,c.MORPH_CLOSE,np.ones((13,11),'uint8'))
 v=c.dilate(v,np.ones((11,11),'uint8'))
 v[:body]=1
 count,label,stats,_=c.connectedComponentsWithStats(v)
 # Connected swath with no frame-shaped matte behind the drips.
 select=label==label[1,1]
 if n>=3263:
  # Ink flowing over the pale desk has little luminance contrast. Bridge
  # the temporary gaps inside the three measured downstream channels.
  for a,b in [(646,770),(827,880),(967,1025)]:
   select[body+85:,a-x:b-x]|=v[body+85:,a-x:b-x]>0
 gate=blur(select.astype('float32'),1.4)
 w=fade(density,.025,.13)
 support=np.maximum(w,np.float32(pressure|grain)*.91)
 support[:body]=1.
 gate*=support
 # Keep only ink-bearing pressure around the type and its neighbouring
 # stipple. The very fine hand and paper edges remain on their own cels.
 outer=c.blur(core.astype('float32'),(17,17))
 lead=fade(outer,.024,.115)
 strong=fade(dev,23.,62.)
 if n>=3178:
  gate*=np.maximum(lead,strong)
 idx=np.arange(len(gate),dtype='float32')
 col=np.arange(gate.shape[1],dtype='float32')
 gate*=fade(idx,8.,17.)[:,None]
 gate*=fade(col,2.,10.)[None,:]*fade(col,gate.shape[1]-3.,gate.shape[1]-11.)[None,:]
 return gate,pressure,grain

class Drips:
 def __init__(self):
  self.p=Press()
 def plan(self,n,b,u):
  m,y,_,_=self.p.box('done',n)
  if n<3178:y=476-(n-3175)
  if n in HOT:m,end=HOT[n]
  else:end=m+523
  l=m-30;t=y-33;r=end+33;v=min(816,y+limits(n))
  q=b[t:v,l:r];bg=u[t:v,l:r]
  body=33+91
  gate,black,grain=wash(q,bg,body,n,l)
  # The orange traverses the lettering before the black sheen catches up.
  rgb=q.astype('float32')
  red=fade(rgb[:,:,2]-rgb[:,:,0],32.,90.)*fade(rgb[:,:,2],115.,193.)
  pressure=fade(rgb[:,:,1],72.,43.)
  bright=fade(rgb[:,:,1],207.,164.)
  solid=pressure
  if n<=3185:
   # Preserve the hot negative of the wipe and all its ragged transitions.
   solid=np.maximum(solid,red)
   bright=np.maximum(bright,red)
  gate*=bright
  rgba=pigment(q,bg,gate,solid,quiet=7.)
  if n<=3185:
   rgba[:,:,3]=np.maximum(rgba[:,:,3],u8(red*gate*255.))
   strong=red>.72
   rgba[strong,:3]=q[strong]
  return rgba,l,t,red
 def pieces(self,n,b,u):
  rgba,x,y,red=self.plan(n,b,u)
  if n<=3185:
   # Keep the moving rust-coloured stroke on its own exposure track.
   # The advancing black letters remain independently editable above it.
   ember=rgba.copy()
   choose=red>.37
   ember[~choose]=0
   rgba[choose]=0
   if ember[:,:,3].max()>0:yield 'Copper',ember,235,x,y
  if n<=3177:
   yield 'AshGround',rgba,237,x,y
   return
  edge=33+73
  names=['Must','Be','Done']
  # Word breaks follow the living type, including its changing lateral
  # advance during the flash. Ink tails share the printing baseline.
  for k,(a,b) in enumerate([(0,211),(211,326),(326,rgba.shape[1])]):
   part=rgba[:,a:b]
   if n<3191:
    yield names[k],part,241+k,x+a,y
   else:
    yield names[k],part[:edge],241+k,x+a,y
    if part[edge:,:,3].max()>0:yield names[k]+'Run',part[edge:],238+k,x+a,y+edge

def run():
 st=stack(A,3175,LAST)
 surface=Surface()
 drips=Drips()
 charts=[];rows=[];isol=[]
 picks=[3175,3176,3177,3178,3180,3182,3185,3204,3228,3244,3258,3264,3267,3268,3277,3282]
 for n,b in frames([m for m,end in takes(3175,LAST)]):
  u=surface.under(n)
  flat=np.full_like(u,189)
  parts=list(drips.pieces(n,b,u))
  for tag,rgba,z,x,y in parts:
   stamp(st,tag+'_'+str(n),rgba,z,n,n+int(n+1 in HOLDS),x,y)
   apply(u,rgba,x,y)
   apply(flat,rgba,x,y)
  x=drips.p.box('done',n)[0]
  y=drips.p.box('done',n)[1] if n>=3178 else 476
  roi=np.s_[y-20:y+95,560:1320 if n<=3185 else 1150]
  low=np.s_[y+95:,565:1148]
  d=c.absdiff(b,u)
  rows.append([n,d[roi].mean(),d[low].mean(),np.sum(d[roi][:,:,1]>50),np.sum(d[low][:,:,1]>50)])
  if n in picks:
   x0,x1=(568,1320) if n<3186 else (560,1148)
   y0,y1=(y-27,y+108) if n<3186 else (y-27,min(816,y+limits(n)+14))
   side=np.s_[y0:y1,x0:x1]
   t=fit(np.hstack([b[side],u[side]]),.82)
   c.putText(t,str(n),(8,24),0,.59,(205,220,254),1,c.LINE_AA)
   charts.append(t)
   isol.append(fit(flat[side],.88))
   print(n,np.round(rows[-1][1:],3),flush=True)
  if n in [3185,3282]:
   desc='Copper' if n==3185 else 'Drips'
   save(R/(desc+'.jpg'),np.vstack(charts))
   save(R/(desc+'Ink.jpg'),np.vstack(isol))
   charts=[];isol=[]
 st.dump()
 np.savetxt(R/'ink_quality.csv',rows,fmt='%.4f',delimiter=',',header='n,body,tail,body50,tail50',comments='')
 print(len(st.layers),'marks',flush=True)
if __name__=='__main__':run()
