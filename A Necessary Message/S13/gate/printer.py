"""Independent copperplates for each line, both crests and small moving glints."""
from .light import setup_scene
from .masks import *
INK=A/'print';INK.mkdir(exist_ok=True)
START=[4811,4815,4819,4827]
WORDS=['For','She','Will','Sing']
BOUNDS=[(43,408),(451,813),(1090,1447),(1484,1874)]
WHITE=np.float32([244.,247.,251.])
VERMILION=np.float32([66.,80.,231.])
def inking(a,d,red=False):
 # Blue holds most information about opacity in the warm clouds.
 # Chroma is more reliable for the vermilion pigment.
 m=d-a
 if red:
  v=VERMILION-a
  chrom=(m[:,:,2]-m[:,:,0])
  alpha=.47*chrom/np.maximum(60.,v[:,:,2]-v[:,:,0])+.53*m[:,:,2]/np.maximum(60.,v[:,:,2])
 else:
  v=WHITE-a
  alpha=(m*v).sum(-1)/np.maximum(600.,(v*v).sum(-1))
 return alpha
def regions(n):
 if n<4858:
  for j,(x,x1) in enumerate(BOUNDS):
   if n>=START[j]:yield WORDS[j],n<=START[j]+1,(x,285,x1,525)
 else:
  yield 'Seal',n<4861 or n>=4884,(355,26,1595,804)
def letter_mask(a,d,red,seal):
 t=inking(a,d,red)
 b,g,r=d.transpose((2,0,1))
 if red:
  st=(t>.247)&(r-g>41.)&(r>77.)&((r-g)-(a[:,:,2]-a[:,:,1])>25.)
 else:
  st=(t>.30)&(b>102.)&(g>111.)
 # Remove isolated dust flecks. Halftone dots next to the main engraving survive.
 count,labels,stats,_=c.connectedComponentsWithStats(expand(st,1).astype('uint8'))
 keep=stats[:,4]>=(10 if seal else 34);keep[0]=0
 solid=st&keep[labels]
 inside=expand(solid,12 if seal else 12)
 d0=c.distanceTransform((~solid).astype('uint8'),c.DIST_L2,3)
 # Thin plateaus of defocus are kept. In the dark sky the tails of blurred
 # letters are much dimmer than the flat face of the type.
 alpha=unit(t)*ease(t,.009,.090)
 alpha*=1.-ease(d0,4.,12. if not red else 8.)
 alpha*=inside
 alpha*=1.-ease(np.abs(t),1.3,2.4)
 return alpha,solid,d0
def ornament(n):
 # Plane in the first white exposure, scaled about the optical centre.
 # Clip out the distant lamps before assigning the ink to the two words.
 dx,dy,mag={4858:(19,17,1.012),4859:(19,17,1.012),4860:(7,6,1.006),4884:(1,-1,.978),4885:(1,-1,.978)}.get(n,(0,0,1.0))
 g=frame(4861 if n<=4860 else 4882)[:,:,1]
 m=(g>164).astype('uint8')
 M=c.getRotationMatrix2D((960,408),0.,mag);M[:,2]+=[dx,dy]
 return expand(c.warpAffine(m,M,(1920,816)),22)[26:804,355:1595]
def plate(n,name,a,d,red):
 white=VERMILION if red else WHITE
 alpha,solid,dist=letter_mask(a,d,red,name=='Seal')
 # Limit the colour variation to small flecks in the chosen pigment.
 # Foreground highlights are free to move separately from the broad seal.
 if name=='Seal' and red:
  if n>=4884:
   # Last red exposure on near-black. Recover the fine low density
   # halftone which is too faint for the threshold in the sunset.
   m=d-a
   strength=.81*m[:,:,2]/np.maximum(34.,VERMILION[2]-a[:,:,2])+.19*m[:,:,1]/np.maximum(23.,VERMILION[1]-a[:,:,1])
   strength=unit(strength)*ease(strength,.025,.084)
   alpha=np.maximum(alpha,strength)
  alpha*=ornament(n)
 h=alpha[...,None]
 rec=(d-a*(1.-h))/np.maximum(.16,h)
 spread=white+np.clip(rec-white,-16. if not red else -24.,14. if not red else 24.)*ease(h,.19,.78)
 out=np.dstack((u8(spread),u8(255.*alpha)))
 return out,solid
def flatten(n,sc,display=False):
 q=frame(n);dst=sc.render(n)
 parts=[]
 for name,red,(x,y,r,b) in regions(n):
  roi=np.s_[y:b,x:r]
  a=dst[roi].astype('float32')
  d=q[roi].astype('float32')
  art,core=plate(n,name,a,d,red)
  parts.append([name,x,y,art])
  over(dst[roi],art)
 if display:
  diff=c.absdiff(q,dst)
  save(S/f'proof_{n}.jpg',np.vstack([fit(np.hstack((q,dst)),.48),fit(np.hstack((u8(diff.astype('float32')*4.5),np.tile(np.uint8([26,26,26]),(816,1920,1)))),.48)]))
  for name,x,y,art in parts:
   if name=='Seal':
    save(S/f'seal_{n}.jpg',art[:,:,3])
 return parts,dst
def sample_print(seq):
 sc=setup_scene(('clouds','masonry','traveller','light'))
 for n in seq:
  parts,dst=flatten(n,sc,True)
  q=frame(n)
  err=c.absdiff(q,dst)
  on=rectmask(n)>0
  print(n,round(float(err.mean()),3),round(float(err[on].mean()),2) if on.any() else 0,round(float(np.percentile(err,99)),1),flush=True)
if __name__=='__main__':sample_print(map(int,sys.argv[1:]))
