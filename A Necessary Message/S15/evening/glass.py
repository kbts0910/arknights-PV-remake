"""Lens edge response, separated from the broad bokeh illumination.

An inverse blur estimate sharpens four image-space orbs during the first
two seconds of the sunset. Fit a local contrast factor to the same
underlying twelve-pixel light cells. Factors are bounded to avoid ringing,
and the excluded solar disc and branch planes remain independent.
"""
from flight import *
GLASS=D/'glass'
GLASS.mkdir(exist_ok=True)
ELEMENTS=['Crown','Ember','GoldRim','LowerFlame']
PX,PY=868,176
WW,HH=526,350
V,U=np.indices((HH,WW),dtype='float32')
U=U*2+PX+.5;V=V*2+PY+.5
def seating():
 return Scene([x/'layers.json' for x in (LAND,SURFACE,HAZE,BOKEH)],0,1080)
def sections(n):
 t,b,a0,a1=aperture(n)
 y0=fade(V,t+1.,t+17.)*fade(V,b-1.,b-21.)
 x0=fade(U,PX+5.,PX+64.)
 exclusion=fade(np.hypot(U-position(n)[0],V-position(n)[1]),84.,119.)
 exclusion*=1.-fade(U,1120.,1054.)*fade(V,476.,551.)
 for key in ELEMENTS:
  path=PATHS[key]
  v=transmission(n,path,U,V)
  if v is None:continue
  yield key,v*x0*y0*exclusion
def response(n,radiance,base,src):
 # Supersampled signed response, then a broad weighted contrast fit.
 flux=remap(radiance,(U-5.5)/12.,(V-137.5)/12.)
 lap=flux-c.GaussianBlur(flux,(29,29),4.05)
 residual=src-base
 lamps=dict(sections(n))
 den=sum(lamps.values())+.034
 mass=fade(np.abs(lap).max(2),.66,2.61)*fade(np.abs(residual).max(2),37.,21.)
 # Prevent a sharp flare crossing the warm sky from bleeding outwards.
 corr=np.sum(lap*residual,2)*mass
 energy=np.sum(lap*lap,2)*mass
 factor=blur(corr,13.4)/np.maximum(.17,blur(energy,13.4))
 power=np.clip(factor,0.,1.58)*fade(np.abs(lap).max(2),.63,1.72)
 for tag,gate in lamps.items():
  v=gate/np.maximum(.64,den)
  sharpen=lap*(power*v)[:,:,None]
  if abs(sharpen).max()<1.8:continue
  pic=veil(base,sharpen)
  pic[pic[:,:,3]<2]=0
  base+=sharpen
  yield tag,pic
def proof(frames,check):
 stage=seating()
 exposure=np.load(D/'radiance.npz')['delta'].astype('float32')
 st=stack(GLASS)
 t0=time.monotonic()
 for n in frames:
  ref=shot(n)[PY-132:PY-132+2*HH,PX:]
  raw=stage.render(n)[PY:PY+2*HH,PX:]
  edit=raw.copy()
  b=c.resize(raw,(WW,HH),interpolation=c.INTER_AREA).astype('float32')
  s=c.resize(ref,(WW,HH),interpolation=c.INTER_AREA).astype('float32')
  outputs=list(response(n,exposure[n-SCENERY],b,s))
  for tag,q in outputs:
   x,y,r,b=bbox(q[:,:,3],2)
   if x>=r or y>=b:continue
   pose=[PX+.5+2.*x,PY+.5+2.*y-256.,2.,1.,0.]
   pic=q[y:b,x:r]
   draw(edit,pic,[pose[0]-PX,pose[1]-PY,*pose[2:]],0)
   if not check:
    st.still('Edge'+tag+'_'+str(n),pic,17.65+.04*ELEMENTS.index(tag),n,n,pose[0],pose[1]+256.,1.,2.)
  yy,bb,*_=aperture(n)
  section=np.s_[yy-PY+3:bb-PY-3,110:]
  e0,e1=[c.absdiff(ref,im)[section] for im in (raw,edit)]
  print(n,len(outputs),np.round([e0.mean(),e1.mean(),np.sqrt(np.mean(e0.astype('float32')**2)),np.sqrt(np.mean(e1.astype('float32')**2))],3),round(time.monotonic()-t0,2),flush=True)
  if n in (5377,5384,5397,5408):
   strip=np.s_[103:475,365:]
   v=np.vstack([q[strip] for q in (ref,raw,edit)])
   save(R/f'EdgeGold_{n}.jpg',v)
 if not check:st.dump();print('Optical edges',len(st.layers),flush=True)
if __name__=='__main__':
 if 'check' in sys.argv:proof([5377,5384,5397,5408,5418,5429],True)
 else:proof(range(SCENERY,5437),False)
