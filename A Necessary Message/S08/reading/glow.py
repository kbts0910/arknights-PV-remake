"""Very low frequency illumination. No scene texture in these forty-eight tone rows."""
from palette import *
from knots import W as WORDS
from Studio.layers import over
FOLDER=D/'light'
class Press:
 def __init__(self):
  self.knots=np.loadtxt(R/'knots.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,len(WORDS),4)
  self.names=list(WORDS)
 def fit(self,k,n):
  return self.knots[hold(n)-FIRST,self.names.index(k)]
 def box(self,k,n):
  if n<WORDS[k][0] or n>WORDS[k][1]:return None
  v,x,y,s=self.fit(k,n)
  w,h=WORDS[k][3][2:]
  return int(round(x)),int(round(y)),int(round(s*w)),int(round(s*h))
 def regions(self,n):
  for k in ['every','scar','a','memory','but','she','knows','what']:
   box=self.box(k,n)
   if box is not None:yield k,box
 def covered(self,n):
  m=np.zeros((816,1920),'uint8')
  if 3068<=n<3144:
   m[:max(275,398-wirelift(n)),:738]=255
  for k,(x,y,w,h) in self.regions(n):
   c.rectangle(m,(x-18,y-18),(x+w+18,y+h+18),255,-1)
  if n>=3175:
   y=470 if n<3178 else self.box('done',n)[1]
   c.rectangle(m,(560,y-25),(1320 if n<=3185 else 1148,min(816,y+length(n))),255,-1)
  return m

def length(n):
 return int(np.interp(n,[3175,3205,3220,3230,3240,3245,3250,3255,3260,3265,3270,3282],[112,113,119,124,140,158,177,208,257,336,458,510]))

class Paper:
 def __init__(self,light=True):
  self.source=read(R/'Guide.png')
  self.source=c.addWeighted(self.source,1.19,blur(self.source,.93),-.19,0)
  self.dy=getdy()
  self.light=light
  if light:self.glow=Scene([FOLDER/'layers.json'])
 def base(self,n):
  q=slide(self.source,Y0+self.dy[n-FIRST],816,c.INTER_LINEAR)
  if self.light:
   for obj,pose in self.glow.byframe[n]:
    from Studio.layers import textures,draw
    draw(q,textures.get(obj['file']),pose)
  return q

def cast(n,b,p,omit):
 # Take only trimmed colour differences at representative positions.
 # A six-by-six sample grid in each 24 px cell rejects passing snow.
 sl=np.s_[2::4,2::4]
 a=b[sl].astype('float32')
 q=p[sl].astype('float32')
 d=a-q
 f=fade(np.max(np.abs(d),axis=2),32.,15.)*(omit[sl]==0)
 f[:2]*=1.15
 f[-2:]*=1.15
 def cells(v):return c.resize(v,(80,34),interpolation=c.INTER_AREA)
 counts=cells(f)
 accum=cells(d*f[:,:,None])
 def smudge(v,x,y):
  return c.GaussianBlur(v,(0,0),x,sigmaY=y,borderType=c.BORDER_REPLICATE)
 result=np.zeros(accum.shape,'float32')
 for x,y in [(8.,5.),(3.5,2.7),(1.4,.75)]:
  hits=smudge(counts,x,y)
  fields=smudge(accum,x,y)/np.maximum(hits,.012)[:,:,None]
  v=fade(hits,.04,.24)[:,:,None]
  result=result*(1.-v)+fields*v
 # Keep the correction a broad cast with no high-frequency detail.
 return result,smudge(cells(q),2.3,1.3)

def glaze():
 st=stack(FOLDER)
 paper=Paper(False)
 press=Press()
 samples=[]
 take=list(takes())
 for n,ref in frames([n for n,last in take]):
  p=paper.base(n)
  omit=press.covered(n)
  if 3068<=n<3144:
   # Between the spray and type, keep the changing charcoal vignette
   # along the upper left margin. Reject white flecks and letter stems.
   up=ref[:408,:738,1].astype('float32')
   dd=up-p[:408,:738,1]
   omit[:408,:738]=np.uint8((dd>15.)|(dd<-32.)|((up>239)&(dd>4.)))*255
   for word,(x,y,w,h) in press.regions(n):c.rectangle(omit,(x-12,y-12),(x+w+12,y+h+12),255,-1)
  d,m=cast(n,ref,p,omit)
  samples.append((d,m))
  if n%20==0:print(n,'cast',np.round(d.mean(axis=(0,1)),2),flush=True)
 gains=np.stack([d for d,m in samples])
 charts=[]
 for i,(n,last) in enumerate(take):
  d,m=samples[i]
  av=gains[max(0,i-2):i+3].mean(axis=0)
  d=av*.67+d*.33
  v=np.max(np.abs(d),axis=2)
  a=np.minimum(.168,np.maximum(v/113.,np.max(np.maximum(d/(257.-m),-d/(m+2.)),axis=2)))
  a[v<.48]=0
  rgba=np.dstack((u8(m+d/np.maximum(.0035,a)[:,:,None]),u8(a*255)))
  # Gradients are sampled at centres of 24-pixel cells, with one border
  # cell added to each side so the four corners keep their full value.
  rgba=c.copyMakeBorder(rgba,1,1,1,1,c.BORDER_REPLICATE)
  st.still('Firelight_'+str(n),rgba,149,n,last,-12.5,119.5,1.,24.)
  if n in [3062,3084,3100,3112,3144,3158,3175,3184,3202,3221,3255,3282]:
   t=fit(u8(115.+d*6.),4.5)
   c.putText(t,str(n),(6,23),0,.6,(255,255,255),1,c.LINE_AA)
   charts.append(t)
 st.dump()
 save(R/'Reflections.jpg',np.vstack([np.hstack(charts[j:j+3]) for j in range(0,12,3)]))

if __name__=='__main__':glaze()
