"""Drive the gate to white, preserving the fleeting pen-and-ink flame scrolls."""
from street import *
F=D/'flare'
def field(n,pic):
 confidence=np.ones(pic.shape[:2],'float32')
 if n>4114:
  for left,right in [(0,222),(1698,1920)]:
   # Bright scrolls leave paired ridges, while the sweep below is smooth.
   region=pic[:,left:right].copy()
   b=region[:,:,0]
   base=c.morphologyEx(b,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(17,17)))
   energy=c.subtract(b,base).astype('float32')
   pressure=fade(energy,2.5,10.)
   confidence[:,left:right]*=1.-c.dilate(pressure,np.ones((5,5),'uint8'))
 stride=12
 glaze=diffuse(pic,confidence,(7.,2.5,.59),stride)
 grid=c.resize(glaze,(1920//stride,len(pic)//stride),interpolation=c.INTER_AREA)
 return c.copyMakeBorder(grid,1,1,1,1,c.BORDER_REPLICATE)
def paint(st,n,full):
 origin=132 if n==4114 else 0
 pic=full[132:948] if origin else full
 mesh=field(n,pic)
 st.still('LastHeat_'+str(n),mesh,2,n,n,-6.5,origin-6.5,1.,12.)
 base=np.zeros_like(pic)
 draw(base,mesh,[-6.5,origin-6.5-256.,12.,1.,0.],origin=origin)
 if n>4114:
  for side,x in [('Left',0),('Right',1688)]:
   p=pic[:,x:x+232];q=base[:,x:x+232]
   width=np.arange(232) if not x else np.arange(232)[::-1]
   gate=fade(width,231.,205.)[None,:]
   glow=mattecut(p,q,gate,2.5,.004)
   # The ornaments have three separate flame tips on each side.
   cuts=Cuts(st,n,n,glow,'Flame'+side,(x,-132))
   for j,(tag,y,b) in enumerate([('Top',0,317),('Coil',315,833),('Heel',831,1091)]):
    cuts.cut(tag,66-j,np.float32([[x-4,y-132],[x+236,y-132],[x+236,b-132],[x-4,b-132]]),1.1)
   overlap(base,glow,x,0)
 # Local directional streaks. Each stroke retains its own position and
 # opacity. The gold silhouette at 4114 survives under the strongest one.
 if n==4117:return
 if n==4114:
  regions=[('Gate',568,33,1590,579),('Ramp',115,259,1420,774),('Sun',0,0,754,474)]
 else:
  regions=[('High',389,0,1546,284),('Sail',467,105,1752,551),
           ('Centre',254,346,1568,714),('Tail',356,624,1667,1080)]
 for k,(label,l,t,r,b) in enumerate(regions):
  sl=np.s_[t:b,l:r]
  p=pic[sl];q=base[sl]
  y,x=np.indices(p.shape[:2],'float32')
  mask=fade(np.minimum.reduce([x,y+40.*int(t==0),r-l-1.-x,b-t-1.-y+40.*int(b==len(pic))]),0.,26.)
  colour=mattecut(p,q,mask,3.,.006)
  x0,y0,x1,y1=bbox(colour[:,:,3],1)
  if x0>=x1 or y0>=y1:continue
  st.still('Flash'+label+'_'+str(n),colour[y0:y1,x0:x1],13+k,n,n,l+x0,t+y0+origin)
  overlap(base,colour,l,t)
def make():
 st=stack(F,4114,LAST)
 for n,p in grab(range(4114,LAST+1),False):paint(st,n,p)
 st.dump()
 sc=Scene([F/'layers.json',D/'aperture/layers.json'],origin=0,h=1080,bg=8)
 pages=[]
 for n,p in grab(range(4114,LAST+1),False):
  q=sc.render(n)
  d=c.absdiff(p,q)
  print(n,np.round(d.mean(axis=(0,1)),3),np.percentile(d,[98,99.97]),flush=True)
  pages.append(fit(np.hstack([q,u8(6.*d)]),.33))
 save(R/'LastLight.jpg',np.vstack(pages))
if __name__=='__main__':make()
