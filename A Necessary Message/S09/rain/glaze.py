"""Keyed gradient lighting. All light probes are 30px or farther apart."""
from inkmask import *
TIMES=(3283,3285,3287,3289,3292,3295,3297,3300,3302,3304,3306,3308,3311,3314,3318,3320,3323,3325,3327,3329,3331,3333,3336,3340,3344,3348,3353,3357,3363,3369,3371,3375,3380,3386,3390,3396,3399)
CORNERS=(3283,3287,3292,3298,3304,3308,3314,3320,3325,3329,3334,3344,3354,3367,3380,3393,3399)
def schedule(n,instants,x=0.,y=0.,scale=1.):
 i=instants.index(n);keys=[]
 t0=instants[i-1] if i else START
 if i:
  t0=max(t0,max([k for k in HOLD if k-1==t0]+[t0]))
  keys.append(key(t0,x,y,scale,0.))
 keys.append(key(n,x,y,scale))
 if i+1<len(instants):keys.append(key(instants[i+1],x,y,scale))
 return keys
def illuminant(n,v):
 # Treat paint, printing and high-frequency luminance edges as missing samples.
 q=area(v[132:948],(480,204)).astype(U)
 b,g,r=cv.split(q)
 d=cv.magnitude(cv.Sobel(g,cv.CV_32F,1,0),cv.Sobel(g,cv.CV_32F,0,1))*.25
 weight=fade(d,8.,2.)*fade(r-b,5.,1.)*fade(r,59.,34.)*fade(g,72.,50.)*fade(b,100.,72.)
 near=area(letterpress(n,(0,132,W,948)),(480,204))
 weight*=fade(near,.045,.004)
 # A few dozen knots determine the wall of darkness. Diffuse each light away
 # from its measurements to carry under the elbows and the opening cuff.
 knots=(64,26)
 w=area(weight,knots)[:,:,None]
 p=area(q*weight[:,:,None],knots)
 floor=np.float32([8.,8.,8.])
 color=(blur(p,1.15)+.008*floor)/(blur(w[:,:,0],1.15)[:,:,None]+.008)
 weight=fade(w,.0,.43)
 color=weight*p/np.maximum(w,.0001)+(1.-weight)*color
 for _ in range(9):color=weight*color+(1.-weight)*blur(color,1.22)
 color=blur(color,.84)
 # Generate two independent illumination fields so the fine axial flare can be adjusted later.
 values=up(color,(640,272))
 return u8(np.maximum(7.,values)),color
def fullgate(p):
 base=np.full((270,480,3),8,np.uint8)
 p.expose('Night.Paper',save('NightPaper',base),1.,START,END,0,0,4.,role='ground')
 gate=np.full((132,1920,3),8,np.uint8)
 ref=save('FrameBar',gate)
 for label,y in [('North',0),('South',948)]:
  p.expose('Gate.'+label,ref,22.,START,END,0,y,role='mask')
 for i,n in enumerate(CORNERS):
  atlas=border(n)
  for j,(y,src) in enumerate([(0,atlas[:11]),(948,atlas[11:])]):
   # Only the 1-D intensity close to either edge is considered.
   edge=src[-1] if not j else src[0]
   line=up(np.maximum(0.,edge[None].astype(U)-8.),(640,1))
   dist=np.arange(44,dtype=U) if j else np.arange(43,-1,-1,dtype=U)
   veil=np.exp(-((3.*dist/19.)**1.44))[:,None,None]
   tex=u8(8.+veil*line*1.28)
   name=('Gate.Top.' if j==0 else 'Gate.Below.')+str(n)
   p.place(name,save(name,tex),22.1+i*.002,schedule(n,CORNERS,0,y,3.),role='edge_light')
def build():
 p=Plan();fullgate(p);records={}
 for n,v in grab(TIMES):
  glints,tone=illuminant(n,v)
  records[str(n)]=tone
  g='Glaze.'+str(n)
  p.place(g,save(g,glints),1.13+TIMES.index(n)*.002,schedule(n,TIMES,0.,132.,3.),role='sky')
  if n%3==0:print(n,'sky',flush=True)
 np.savez_compressed(str(QA/'glaze.npz'),**records)
 p.finish('lights')
if __name__=='__main__':build()
