"""Thin letterpress and the separate large white SCARS brush mark."""
from glow import *
from Studio.layers import draw,textures
LETTERS=D/'type'
NAMES={'every':'Every','scar':'Scars','a':'Article','memory':'Memory','but':'But','she':'She','knows':'Knows','what':'What'}
SAMPLES={'every':3062,'scar':3138,'memory':3110,'a':3110,'but':3168,'she':3201,'knows':3201,'what':3201}

class Surface:
 def __init__(self):
  self.paper=Paper()
  self.scn=Scene([D/'snow/layers.json',D/'wire/layers.json'])
 def under(self,n):
  u=self.paper.base(n)
  for o,p in self.scn.byframe[n]:draw(u,textures.get(o['file']),p)
  return u

def pigment(q,u,gate,firm,quiet=4.):
 # Recover the opaque indigo and the lighter irregular screen around it.
 # Signed contrast with the already composited lower layers isolates
 # pigment without copying an opaque rectangle of the painting.
 a=q.astype('float32')
 b=u.astype('float32')
 d=a-b
 v=np.max(np.abs(d),axis=2)
 ink=(q[:,:,1]<76)
 colour=np.where(ink[:,:,None],np.float32([59,40,29]),np.float32([145,136,120]))
 axis=colour-b
 alpha=unit(np.sum(axis*d,axis=2)/np.maximum(65.,np.sum(axis*axis,axis=2)))
 bound=np.max(np.maximum(d/(256.-b),-d/(b+1.)),axis=2)
 alpha=np.maximum(alpha,np.maximum(unit(v/136.),bound))
 alpha=np.maximum(alpha,firm*fade(v,4.,24.)*.972)
 alpha*=fade(v,quiet,quiet+6.)
 return restore(q,u,gate,alpha,suppress=.016)

def chalk_field(n,shape):
 # Curves in the moving typography coordinates. The first spatter is
 # still compressed to the left, and opens into legible letters later.
 shift=wirelift(n)-wirelift(3075)
 if n==3068:pieces=[[-12,117,120,85,187,122,255,117,374,48,552,97,539,175,518,286,383,335,278,277,238,259,224,345,155,351,125,294,28,285]]
 elif n==3069:pieces=[[-5,85,128,128,251,108,412,96,509,76,674,118,572,179,681,273,524,339,354,269,305,348,246,347,172,267,63,320,-5,307]]
 else:
  pieces=[[-12,63,94,60,112,177,109,241,91,328,-15,327],
          [79,145,109,117,179,112,272,128,259,191,202,180,270,213,253,269,125,276,83,237],
          [239,222,294,112,311,69,347,105,375,225,374,353,325,383,297,333,303,264,276,332,240,333],
          [367,125,415,99,440,123,464,113,481,125,495,96,523,105,527,208,493,218,482,274,424,245,366,256],
          [507,127,523,71,616,101,740,114,729,169,612,203,643,218,734,214,690,290,578,326,505,298]]
  if n<3074:
   pieces.append([198,161,290,101,332,146,325,363,214,369,213,244])
   pieces.append([329,79,427,94,524,129,559,296,458,318,420,232,367,199])
   pieces.append([13,228,137,226,115,333,0,326])
   pieces.append([587,213,723,193,706,293,595,323])
 mask=np.zeros(shape,'uint8')
 for pts in pieces:
  c.fillPoly(mask,[np.int32(pts).reshape(-1,2)-np.int32([0,shift])],255,c.LINE_AA)
 return blur(mask.astype('float32')/255.,4.)

class Typeset:
 def __init__(self):
  self.press=Press()
  self.templates={}
  refs=dict(frames(SAMPLES.values()))
  for k,n in SAMPLES.items():
   x,y,w,h=self.press.box(k,n)
   if k=='scar':h+=14 # The calligraphic C drops below the straight cap baseline.
   m=refs[n][y:y+h,x:x+w,1]
   # Apertures within the narrow type may be pale. Only dark stems seed
   # the stipple distance. The texture is measured anew on each exposure.
   mask=(m<72)
   if k=='knows':
    q=refs[n][y:y+h,x:x+w]
    mask&=q[:,:,0]<108
   self.templates[k]=np.uint8(mask)*255
 def white(self,n,b,u):
  wire=wirelift(n)
  x0=0;y0=0
  x1=743;y1=min(414,417-max(0,wire-22))
  q=b[:y1,:x1]
  bg=u[:y1,:x1]
  diff=q.astype('float32')-bg
  green=q[:,:,1].astype('float32')
  dist=diff[:,:,1]
  # The separate rough white pigment lightens the oil in evolving
  # splashes. Exclude the thin type and its granular grey shadow.
  marks=np.zeros(green.shape,'uint8')
  for k,(x,y,w,h) in self.press.regions(n):
   c.rectangle(marks,(x-17,y-17),(x+w+17,y+h+17),1,-1)
  core=np.uint8((green>201)&(q[:,:,2]>179)&(dist>9))
  vicinity=c.dilate(core,np.ones((14,14),'uint8'))
  support=fade(green,128.,189.)*fade(dist,3.,12.)*vicinity
  support[marks>0]*=fade(green,177.,210.)[marks>0]
  envelope=chalk_field(n,green.shape)
  support*=envelope
  a=unit(dist/np.maximum(12.,248.-bg[:,:,1].astype('float32')))
  alpha=np.maximum(a,unit(np.max(diff,axis=2)/152.))
  rgba=restore(q,bg,support,alpha,suppress=.021)
  # Supply a few millimetres of underlap beneath the overprinted black
  # strokes. Do not transfer any part of the black lettering into this cel.
  art=rgba[:,:,3]
  closed=c.morphologyEx(art,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(13,13)))
  bright=np.uint8((green>225)&(dist>15)&(diff[:,:,2]>11)&(art>103))
  solid=c.blur(bright.astype('float32'),(21,21))>.135
  hide=(marks>0)&(green<78)&(closed>art+0.)&(art<190)&solid&(envelope>.6)
  rgba[hide,:3]=(248,247,248)
  rgba[hide,3]=closed[hide]
  return rgba
 def setword(self,k,n,box,b,u):
  x,y,w,h=box
  s=self.press.fit(k,n)[3]
  if k=='scar':h+=round(14*s)
  pad=int(round(22*s))+5
  x0=max(0,x-pad);y0=max(0,y-pad)
  x1=min(1920,x+w+pad);y1=min(816,y+h+pad)
  m=np.zeros((y1-y0,x1-x0),'uint8')
  m[y-y0:y+h-y0,x-x0:x+w-x0]=c.resize(self.templates[k],(w,h),interpolation=c.INTER_LINEAR)
  dist=c.distanceTransform(np.uint8(m<92),c.DIST_L2,5)
  q=b[y0:y1,x0:x1]
  bg=u[y0:y1,x0:x1]
  g=q[:,:,1].astype('float32')
  # The stipple falls off about 14 px beyond the hairline type.
  gate=fade(dist,s*21.+2.,s*15.+.9)
  gate*=np.maximum(fade(g,200.,164.),fade(dist,7.,3.))
  # The white flash and halo on the SCARS overprint hide fine pieces
  # of the wire. Allow their full value in the interior.
  if k in ['every','scar','memory','she','knows','but']:
   gate=np.maximum(gate,fade(dist,15.,10.))
  firm=fade(g,85.,51.)*fade(dist,s*7.,2.)
  rgba=pigment(q,bg,gate,firm)
  return x0,y0,rgba

def apply(u,rgba,x=0,y=0):
 over(u[y:y+rgba.shape[0],x:x+rgba.shape[1]],rgba)

def run():
 st=stack(LETTERS)
 frame=Surface()
 title=Typeset()
 pages=[];tiles=[]
 checks=[3067,3068,3075,3079,3083,3108,3138,3144,3147,3151,3164,3186,3232,3282]
 for n,b in frames([m for m,end in takes()]):
  u=frame.under(n)
  stop=n+int(n+1 in HOLDS)
  if 3068<=n<=3143:
   white=title.white(n,b,u)
   stamp(st,'DryBrush_'+str(n),white,219,n,stop)
   apply(u,white)
  for i,(k,box) in enumerate(title.press.regions(n)):
   x,y,rgba=title.setword(k,n,box,b,u)
   stamp(st,NAMES[k]+'_'+str(n),rgba,225+list(NAMES).index(k),n,stop,x,y)
   apply(u,rgba,x,y)
  if n in checks:
   q=np.s_[:527,:758] if n<3144 else np.s_[25:552,:752]
   a=fit(np.hstack([b[q],u[q]]),.67)
   c.putText(a,str(n),(5,21),0,.62,(30,82,213),1,c.LINE_AA)
   tiles.append(a)
   score=round(float(np.mean(c.absdiff(b[q],u[q]))),3)
   print(n,score,'type',flush=True)
  if n in [3138,3282]:
   save(R/('EarlyType.jpg' if n==3138 else 'LaterType.jpg'),np.vstack(tiles));tiles=[]
  if n%25==0:print(n,'through',flush=True)
 st.dump()
 print(len(st.layers),'impressions',flush=True)
if __name__=='__main__':run()
