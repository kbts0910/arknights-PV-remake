"""Segment the two barbed chains in their own moving coordinates."""
from glow import *
WIRES=D/'wire'
def group(n):return 0 if n<3144 else 1
def delta(press,n):
 i=group(n)
 _,x,y,_=press.fit('barb'+str(i),n)
 return (round((319,268)[i]-x),round((642,420)[i]-y))

def translate(a,x,y,size=(840,978)):
 return c.warpAffine(a,np.float32([[1,0,x],[0,1,y]]),size,flags=c.INTER_NEAREST)

def makepaths():
 # Infer a narrow envelope from repeated clear impressions. Relative
 # registration is measured at the crossing, not at a dark word.
 press=Press()
 paper=Paper(False)
 ids=[3062,3063,3064,3066,3070,3074,3078,3082,3089,3097,3104,3110,3117,3124,3131,3138,3140,3142,3143,
      3144,3145,3146,3147,3149,3151,3155,3163,3169,3175,3186,3195,3201,3216,3232,3249,3262,3279,3282]
 m=np.zeros((2,978,840),'float32')
 counts=np.zeros_like(m)
 for n,b in frames(ids):
  plane=group(n)
  sx,sy=delta(press,n)
  clean=paper.base(n)
  v=c.subtract(clean[:,:810,1],b[:,:810,1])
  g=b[:,:810,1]
  valid=press.covered(n)[:,:810]==0
  hits=((v>=12)&(g<100))|((v>=7)&(g<42))
  if plane==0:
   valid[:max(0,368-sy)]=False
  m[plane]+=translate(np.float32(valid&hits),sx+12,sy+12)
  counts[plane]+=translate(np.float32(valid),sx+12,sy+12)
 for i in range(2):
  ratio=m[i]/np.maximum(1,counts[i])
  # Keep lines with persistent ink and a small allowance for the changing
  # grain. Strokes freshly entering from the bottom may occur only once.
  active=(m[i]>=2)&(ratio>.18)
  if not i:active[879:]|=(ratio[879:]>.33)
  label,ids,stats,_=c.connectedComponentsWithStats(c.dilate(np.uint8(active),np.ones((5,5),'uint8')),8)
  active&=stats[ids,4]>58
  # Canonical fibre pressure supplies the hidden part where type passes
  # in front. Keep the moving original grains everywhere else.
  core=u8(255*fade(ratio,.08,.91))
  core[c.dilate(np.uint8(active),np.ones((3,3),'uint8'))==0]=0
  save(R/('Pressure%d.png'%i),core)
  bands=c.dilate(np.uint8(active)*255,np.ones((9,9),'uint8'))
  save(R/('Wire%d.png'%i),bands)
  save(R/('Stroke%d.jpg'%i),np.dstack([bands,u8(255*ratio),u8(210.*active)]))
  print('wire',i,active.sum(),np.count_nonzero(bands),flush=True)



class Barb:
 def __init__(self):
  self.press=Press()
  self.pressure=[read(R/('Pressure%d.png'%i)) for i in range(2)]
  self.support=[read(R/('Wire%d.png'%i)) for i in range(2)]
  self.support[0][750:,:101]=0
  self.support[0][905:]=0
  self.support[1][771:]=0
  self.support[1][432:,586:]=0
  # The fine descending diagonal crosses the type for most of the shot.
  # Restore its envelope over the registered exclusions.
  p=[(419,341),(409,355),(395,372)]
  c.polylines(self.support[1],[np.int32(p)+np.int32([12,12])],False,255,7,c.LINE_AA)
 def envelope(self,n):
  x,y=delta(self.press,n)
  return translate(self.support[group(n)],-12-x,-12-y,(820,816))
 def sheet(self,n,ref,bg):
  m=self.envelope(n)
  x,t,r,b=bbox(m,2)
  gate=blur(m[t:b,x:r].astype('float32')/255.,.86)
  u=bg[t:b,x:r]
  q=ref[t:b,x:r]
  v=u[:,:,1].astype('float32')
  g=q[:,:,1].astype('float32')
  neg=v-g
  # Printed indigo. Preserve the sparse border grains in the pressure
  # map, discarding illumination differences on the bare paper.
  support=np.maximum(fade(g,156.,83.),fade(neg,12.,33.))*fade(neg,4.,14.)
  opaque=fade(g,53.,31.)*fade(neg,2.,9.)
  raw=unit(neg/np.maximum(v-25.,10.))
  a=np.maximum(.94*opaque,support*np.maximum(raw,.34))
  a[gate<.012]=0
  rgba=restore(q,u,gate,a,suppress=.018)
  hide=np.zeros((b-t,r-x),'uint8')
  for k,(qx,qy,w,h) in self.press.regions(n):
   c.rectangle(hide,(qx-8-x,qy-8-t),(qx+w+8-x,qy+h+8-t),255,-1)
  if np.any(hide):
   dx,dy=delta(self.press,n)
   ratio=translate(self.pressure[group(n)],-12-dx-x,-12-dy-t,(r-x,b-t))
   # Use a narrow manually drawn centreline across the SHE and KNOWS
   # crossings where the same barbs are hidden for long spans.
   if n>=3144:
    shift=np.int32([dx+x,dy+t])
    c.polylines(ratio,[np.int32([[420,341],[410,355],[395,372]])-shift],False,164,1,c.LINE_AA)
   select=blur(hide.astype('float32')/255.,2.3)[:,:,None]
   hidden=np.empty_like(rgba)
   hidden[:,:,:3]=(62,41,28)
   hidden[:,:,3]=u8(ratio*gate)
   rgba=u8(rgba*(1.-select)+hidden*select)
  return x,t,rgba

def exposures():
 st=stack(WIRES)
 p=Paper()
 pen=Barb()
 ids=[3062,3093,3138,3144,3156,3201,3278]
 views=[]
 for n,b in frames([a for a,e in takes()]):
  u=p.base(n)
  x,t,rgba=pen.sheet(n,b,u)
  stamp(st,('HookLower_' if n<3144 else 'HookUpper_')+str(n),rgba,212,n,n+int(n+1 in HOLDS),x,t)
  if n in ids:
   v=np.zeros((816,820,3),'uint8')+205
   over(v[t:t+rgba.shape[0],x:x+rgba.shape[1]],rgba)
   if n<3144:v=v[277:]
   else:v=v[:539]
   c.putText(v,str(n),(9,24),0,.7,(114,115,144),1,c.LINE_AA)
   views.append(fit(v,.65))
  if n%25==0:print(n,'hook',flush=True)
 st.dump()
 views.append(np.zeros_like(views[0])+205)
 save(R/'Hooks.jpg',np.vstack([np.hstack(views[i:i+2]) for i in range(0,len(views),2)]))
if __name__=='__main__':
 if '--expose' not in sys.argv:makepaths()
 exposures()
