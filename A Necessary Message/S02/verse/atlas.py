from Studio.source import *
D=ROOT/'S02'/'verse'
R=ROOT/'S02'/'diagnostics'
R.mkdir(exist_ok=True,parents=True)
trace=np.loadtxt(ROOT/'Session08/trace.csv',delimiter=',')
tick=np.cumsum(trace[:,1]>1.20)
def step(n):
 return int(tick[n]-tick[840])
def scroll(n):return step(n)*(20/3.)
def sample(n):return footage(740,1125,(0,-124,1920,816))[n-740]
def measure():
 a=footage(740,1125,(0,-124,1920,816))
 masks={n:(flags(a[n-740])>63).astype(np.uint8) for n in range(840,1100,4)}
 for gap in [12,36,60,84]:
  results=[]
  for n in range(844,1096-gap,12):
   old,new=masks[n],masks[n+gap]
   nstep=step(n+gap)-step(n)
   dy=round(scroll(n+gap)-scroll(n))
   scores=c.matchTemplate(old[dy-13:,::2],new[:816-dy-13,::2],c.TM_CCORR_NORMED).ravel()
   results.append([n,dy-13+int(scores.argmax()),nstep,float(scores.max())])
  r=np.array(results);print(gap, np.median(r[:,1]/r[:,2]).round(4),np.round(r[:,1]-r[:,2]*20/3.,1),np.round(r[:,3],2))
def plate():
 # Recover a continuous ribbon and separate shadow illustrations on a common scroll.
 a=footage(740,1125,(0,-124,1920,816))
 h=2816
 n0=320
 tags=list(range(821,1102,3))
 y=[n0+round(scroll(n)) for n in tags]
 red=np.zeros((h,1920,4),np.uint8)
 grey=np.full((h,1920),242,np.uint8)
 conf=np.zeros_like(grey)
 # Colour consensus on aligned exposures. Suppress letter cutouts and unrelated warm particles.
 for top in range(0,h,72):
  bot=min(h,top+72)
  sub=[];mask=[];scores=[];monos=[];vs=[]
  for n,dy in zip(tags,y):
   if dy>=bot or dy+816<=top:continue
   tile=np.full((bot-top,1920,3),242,np.uint8)
   lo,hi=max(dy,top),min(dy+816,bot)
   tile[lo-top:hi-top]=a[n-740,lo-dy:hi-dy]
   vis=np.zeros((bot-top,1),np.uint8);vis[lo-top:hi-top]=1
   b,g,r=c.split(tile)
   ink=(c.subtract(r,b)>28)&(c.subtract(r,g)>12)
   mask.append(ink);vs.append(vis)
   scores.append(np.where(ink,255,c.cvtColor(tile,c.COLOR_BGR2GRAY)))
   sub.append(tile)
  if not sub:continue
  votes=np.sum(mask,axis=0)/np.maximum(1,np.sum(vs,axis=0))
  cov=unit((votes-.48)/.29)
  # Select representative ink for each texel; solve colour independently from coverage.
  ink=np.stack(sub)
  ink[~np.stack(mask)]=0
  strength=np.sum(mask,axis=0)
  med=np.sum(ink,axis=0,dtype=np.int32)/np.maximum(strength,1)[:,:,None]
  red[top:bot,:,:3]=u8(med)
  red[top:bot,:,3]=u8(cov*255)
  grey[top:bot]=np.median(np.stack(scores),axis=0).astype(np.uint8)
  conf[top:bot]=u8(255*votes)
  if top%360==0:print('ribbon',top,flush=True)
 save(R/'ribbon.png',red)
 save(R/'registration.png',grey)
 save(R/'presence.png',conf)
 for f,im in [('ruby',red),('plate',grey),('vote',conf)]:
  if im.ndim==3:
   v=im[:,:,3:4]/255.
   im=u8(im[:,:,:3]*v+242*(1-v))
  save(R/(f+'.jpg'),fit(im,.51))
if __name__=='__main__':
 if 'measure' in sys.argv:measure()
 else:plate()
