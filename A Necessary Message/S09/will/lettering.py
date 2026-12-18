"""Draw four editable type blocks in the amber printing pass.

The print density and horizontal spread are measured independently of paper,
lace and paint. Only an alpha field and a sparse palette travel into the new
letterforms. A smaller per-letter rig can be generated with letters.py.
"""
from stage import *
STAMP=(0,503,1920,948)
LABEL=(1238,804,1480,885)
def parts_for(role):
 return {'layers':[q for q in json.loads((D/'shared.json').read_text(encoding='utf8'))['layers'] if q.get('role')==role]}
def geometry(n):
 if n==3549:return [(557,503,1011,738),(1011,503,1442,738),(607,738,846,948),(846,738,1477,948)]
 if n==3550:return [(163,503,980,738),(980,503,1788,738),(386,738,798,948),(798,738,1633,948)]
 if n==3551:return [(88,503,982,738),(982,503,1840,738),(356,738,768,948),(768,738,1642,948)]
 if n==3552:return [(45,503,790,738),(1200,503,1890,738),(322,738,742,948),(742,738,1640,948)]
 if n==3553:return [(32,503,644,738),(1316,503,1910,738),(315,738,734,948),(734,738,1642,948)]
 if n==3554:return [(19,503,569,738),(1356,503,1919,738),(314,738,721,948),(721,738,1646,948)]
 if n==3555:return [(6,503,548,738),(1370,503,1920,738),(290,738,709,948),(730,738,1647,948)]
 if n==3587:return [(0,503,512,738),(1470,503,1920,738),(170,738,665,948),(761,738,1794,948)]
 return [(0,503,521,738),(1390,503,1920,738),(227,738,712,948),(728,738,1701,948)]
def roi(m,r):
 l,t,x,y=r
 return m[t-STAMP[1]:y-STAMP[1],l:x]
def pigment(v):
 b,g,r=cv.split(U(v))
 bright=np.uint8((r-b>128.)&(r>209.)&(g<143.)&(b<94.)&(g>90.)&(b>49.))
 bright=cv.erode(bright,None,iterations=2)
 samples=v[bright>0]
 mean=np.median(samples,axis=0)
 # A broad, independent 48 x 11 distribution of pigment. The bloom
 # around serifs uses a second, slightly more golden mixture.
 size=(48,11);k=U(bright)
 weight=blur(area(k,size),.63)
 cell=blur(area(U(v)*k[:,:,None],size),.63)
 color=(cell+.019*mean)/(weight+.019)[:,:,None]
 palette=np.minimum(np.maximum(color,mean-U([6.,10.,4.])),mean+U([7.,11.,4.]))
 return up(U(palette),(1920,v.shape[0])),mean
def pressure(v,base,n,density):
 ink,mean=pigment(v)
 b,g,r=cv.split(U(v))
 delta=U(v)-base
 B,G,R=cv.split(delta)
 def project(ton):
  d=ton-base
  ab=np.sum(d*delta,axis=2)
  a=clip(ab/np.maximum(60.,np.sum(d*d,axis=2)))
  return a
 a=project(ink)
 # Warm glow travels along the thin stems and continues beyond the hard
 # parts of the impression. Its radius varies along the dragged strokes.
 softpart=blur(a*(1.-a),2.4)
 halos=clip(softpart*4.)
 amber=ink+halos[:,:,None]*U([1.,14.8,5.])
 # A second palette axis distinguishes a golden bloom from a sparse
 # impression on pale stock. Estimate its amplitude orthogonally to
 # the depth of the red pigment, with a 1.8 px energy filter.
 axis=U([-.28,1.,.17])
 d=amber-base
 axis=axis-np.sum(d*axis,axis=2)[:,:,None]/np.maximum(130.,np.sum(d*d,axis=2))[:,:,None]*d
 denom=np.maximum(.19,np.sum(axis*axis,axis=2))
 field=np.sum(delta*axis,axis=2)/denom
 gate=fade(a,.05,.39)*fade(r-b,15.,74.)
 wet=blur(field*gate,1.35)/(blur(a*gate,1.35)+.048)
 wet=np.clip(wet,-9.,33.)
 amber+=wet[:,:,None]*U([-.27,.96,.16])
 alpha=project(amber)
 # Remove luma scaling at the bottom aperture and forbid isolated warm
 # chroma left from the satin. Amber is the only material applied here.
 strength=np.maximum(fade(r-b,23.,61.)*fade(g-b,-7.,25.),fade(R-B,3.5,29.))
 candidate=fade(r,101.,184.)*strength
 consistency=np.mean(abs(delta-(amber-base)*alpha[:,:,None]),axis=2)
 candidate*=np.maximum(fade(consistency,47.,21.),fade(r-b,104.,152.))
 support=np.maximum(fade(R-B,3.,16.),fade(alpha,.09,.28))
 alpha*=np.maximum(.89*candidate,fade(r-b,33.,89.)*support)
 alpha*=fade(alpha,.012,.044)
 alpha*=fade(np.arange(STAMP[1],948)[:,None],505.,519.)
 alpha*=fade(np.arange(STAMP[1],948)[:,None],950.,946.)
 # Do not let the small brown typeset overprint cut holes in the larger
 # letters. Fill only the open parts of this 242 x 81 mask.
 march=roi(alpha,LABEL)
 mask=cv.dilate(np.uint8(density>.093),None,iterations=1)
 clean=cv.inpaint(u8(march*255.),mask,2,cv.INPAINT_NS)
 march[mask>0]=U(clean[mask>0])/255.
 # A moving support window provides the four word spaces and prevents
 # neighbours being picked up across the open centre.
 surfaces=[]
 layout=geometry(n)
 for j,(l,t,r0,b0) in enumerate(layout):
  upper=j<2
  bounds=(l,t if upper else 722,r0,754 if upper else b0)
  value=roi(alpha,bounds).copy()
  x,y=rectmap(bounds)
  # Interlock the two rows along the baseline. The foot serifs at the
  # far right are slightly lower than the last letter of THE.
  top_at=(x>=layout[0][0])&(x<layout[0][2])|(x>=layout[1][0])&(x<layout[1][2])
  bottom_at=(x>=layout[2][0])&(x<layout[2][2])|(x>=layout[3][0])&(x<layout[3][2])
  ends=(x>1640)&(n<3587)
  cut=738+2*(x>1440)+10*ends
  side=top_at&((y<cut)|~bottom_at)
  value*=side if upper else ~side
  if n>=3556 and j==0:
   end=np.interp(n,[3556,3558,3562,3568,3578,3584,3586,3587],[503.,486.,470.,459.,452.,440.,451.,497.])
   value*=fade(x,end,end-9.)
  if n>=3556 and n<3587 and j==2:
   left=np.interp(n,[3556,3568,3578,3586],[304.,283.,271.,249.])
   value*=fade(x,left,left+9.)
  seed=cv.dilate(U(value>.33),None,iterations=5)
  soft=blur(seed,2.65)
  value*=np.maximum(.85*fade(value,.06,.19),soft)
  connected,labels,stats,centres=cv.connectedComponentsWithStats(np.uint8(value>.095),8)
  valid=np.uint8(stats[:,4]>=(5 if n<3556 or n==3587 else 13));valid[0]=0
  radius=blur(U(cv.dilate(valid[labels],None,iterations=3)),2.1)
  value*=radius
  surfaces.append((bounds,roi(amber,bounds),clip(value)))
 return surfaces,mean
def plan(p,n,components):
 for j,(tag,(rect,field,alpha)) in enumerate(zip(('THE','WILL','TO','SURVIVE'),components)):
  word='Print.%s.%d'%(tag,n)
  ref=save(word,paint(field,alpha))
  p.expose(word,ref,15.1+.05*j,n,n+int(n+1 in HOLD),rect[0],rect[1],role='moving_type',word=tag)
def build(a=3549,b=3587):
 p=Plan()
 # Lace sits under the red type. The small shadow and small capitals sit over it.
 stage=scene(PARTS+[parts_for('white_lace')],STAMP[1],STAMP[3]-STAMP[1],0)
 cap=parts_for('march')
 low=scene([cap],LABEL[1],LABEL[3]-LABEL[1],0)
 high=scene([cap],LABEL[1],LABEL[3]-LABEL[1],255)
 metrics=[]
 for n,v in grab(samples(range(a,b+1))):
  value=v[box(STAMP)]
  bg=stage.render(n)
  density=1.-(U(high.render(n)[:,LABEL[0]:LABEL[2],1])-U(low.render(n)[:,LABEL[0]:LABEL[2],1]))/255.
  mesh,color=pressure(value,bg,n,density)
  plan(p,n,mesh)
  white=np.zeros(value.shape[:2],U)
  image=bg.copy()
  for j,(rect,field,coverage) in enumerate(mesh):
   roi(white,rect)[:]=coverage
   dst=roi(image,rect)
   dst[:]=u8(U(dst)*(1.-coverage[:,:,None])+field*coverage[:,:,None])
  difference=U(cv.absdiff(value,image))
  avg=np.mean(difference[white>.18])
  score=float(np.mean(difference))
  metrics.append([n,*color,score,avg])
  print(n,'title',round(score,3),round(float(avg),3),flush=True)
  if n in (3549,3550,3551,3552,3555,3557,3568,3578,3584,3587):
   dump('title%d'%n,np.vstack([value,image,cv.cvtColor(u8(white*255.),cv.COLOR_GRAY2BGR),u8(difference*3.)]))
   dump('outline%d'%n,cv.cvtColor(u8(white*255.),cv.COLOR_GRAY2BGR))
 np.savetxt(str(QA/('print_%d.csv'%a)),metrics,delimiter=',',fmt='%.5f')
 p.finish('title' if a==3549 and b==3587 else 'title'+str(a))
if __name__=='__main__':build(*[int(a) for a in sys.argv[1:]])
