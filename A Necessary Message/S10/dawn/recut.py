"""Re-cut fine edges from the most in-focus of a small set of registered strikes.
Only the clean impressions and their local control points are retained."""
from .scroll import *
def edge(q):
 on=c.GaussianBlur(q,(5,5),.85)
 h=c.Sobel(on,-1,1,0);v=c.Sobel(on,-1,0,1)
 mag=h*h+v*v
 out=c.resize(mag,(W2,H2),interpolation=c.INTER_AREA)
 return c.GaussianBlur(out,(0,0),1.55)
def sharp(n,base):
 g=neutral(n)
 if n<3712:g=unit((g-.019)*1.055)
 else:g=unit((g-.067)*1.138)
 # Use the sharp, well lit outer edge of a spiral when one portion is lost
 # in a moving specular highlight.
 trusted=c.dilate(base,np.ones((25,25),'uint8'))
 trusted=unit(trusted*6.3)
 g*=trusted
 return g
def strike(tag,ref,ll):
 proto=block(tag)
 base=sharp(ref,proto)
 imgs=[base];quality=[edge(base)*1.12]
 for n in ll:
  a=sharp(n,proto)
  motion=lane(n,a,base)
  g=unit(pull(a,motion))
  # Penalise ambiguous displaced type, especially over another character.
  match=c.resize(np.abs(g-base),(W2,H2),interpolation=c.INTER_AREA)
  val=edge(g)*np.clip(1.-2.*match,.25,1.)
  imgs.append(g);quality.append(val)
  print(n,flush=True)
 scores=np.asarray(quality)
 best=np.max(scores,axis=0)
 # Limit the contribution of any second strike to the genuinely blurred parts.
 prob=((scores+.0001)/(best+.001)[None,:,:])**9.
 prob/=np.maximum(.0001,prob.sum(0))
 out=np.zeros_like(base)
 for a,z in zip(imgs,prob):
  mask=c.resize(z,(W,H),interpolation=c.INTER_CUBIC)
  out+=a*unit(mask)
 out=unit(base*.29+out*.71)
 out=unit((out-.039)*1.073)
 if tag=='Mad':
  # Use the brightest portions of the lights, remove haze between characters.
  active=c.dilate(unit((proto-.13)*3.7),np.ones((17,17),'uint8'))
  out*=unit(active*1.75)
 out[out<.035]=0.
 # Type should not include bird strokes or floating particles.
 labels=c.connectedComponentsWithStats((out>.01).astype('uint8'))
 noise=labels[2][:,c.CC_STAT_AREA]
 out[noise[labels[1]]<5]=0.
 save(FORMS/(tag+'Plate.png'),u8(out*255.))
 save(Q/f'press_{tag}.jpg',u8(out*255.))
 valid=read(FORMS/'labels.png')
 names=list(json.loads((FORMS/'parts.json').read_text()))
 parts={}
 for j,key in enumerate(names,1):
  crop=u8(out*(valid==j)*255.)
  x,y,w,h=c.boundingRect(crop)
  if not w:continue
  save(FORMS/(tag+'Plate')/f'{key}.png',crop[y:y+h,x:x+w])
  parts[key]=[j,x,y,w,h]
 (FORMS/(tag+'Plate')/'layout.json').write_text(json.dumps(parts,indent=1),encoding='utf8')
def lattice(n):
 tag=prefix(n)+'Plate'
 b,d=photo(n)
 f=face(tag)
 motion=lane(n,f,intensity(n,d))
 # Correct for two neighbouring, locally shifted strokes. Position keys are
 # stored separately from the ink strength and focal controls.
 g=lane(n,unit(pull(f,motion)),intensity(n,d))
 motion+=g*.83
 pressure=choose(tag,n,pull(d,motion,inv=True))
 return motion,pressure
def calculate(seq):
 t=time.perf_counter()
 for j,n in enumerate(seq):
  v,p=lattice(n)
  np.save(KEYS/f'reg_{n}.npy',np.dstack([v,p]).astype('float16'))
  if j%10==0 or j==len(seq)-1:print(n,round(time.perf_counter()-t,2),flush=True)
def recut():
 strike('Chalk',3699,[3692,3694,3696,3701,3703,3705])
 strike('Mad',3796,[3712,3752,3771,3787,3805,3821,3836,3848,3856,3875])
if __name__=='__main__':
 if 'reuse' not in sys.argv:recut()
 seq=[int(n) for n in sys.argv[1:] if n.isdecimal()]
 calculate(seq or exposures())
