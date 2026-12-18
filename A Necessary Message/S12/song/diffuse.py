"""Fit incident light through a 120 by 68 mesh. The colour of visible paper
is estimated behind the lettering, so the lettering remains editable.
This layer has no texture-scale detail and is independent of the source video
after construction. The grip, petals and dark ink stay on separate plates."""
from validate import *
from Studio.layers import draw, textures
import time
DIM=(640,360)
MESH=(120,68)
def prepress(sc,n):
 def expose(screen,item,k,n):
  if item['z']>=13:
   # The ink is at native scale. Compute transmittance once for every
   # exposed layer. No information from a covered part reaches the mesh.
   assert k[2]==1 and abs(k[4])<.0001,item['name']
   tex=textures.get(item['file'])
   x,y=round(k[0]),round(k[1])+256
   ox,oy=max(0,x),max(0,y)
   right,bottom=min(W,x+tex.shape[1]),min(H,y+tex.shape[0])
   if right<=ox or bottom<=oy:return True
   if tex.shape[2]==4:
    grey=tex[oy-y:bottom-y,ox-x:right-x,3]
    matte[oy:bottom,ox:right]*=1.-U(grey)*(k[3]/255.)
   else:matte[oy:bottom,ox:right]*=1.-k[3]
   if not under:under.append(screen.copy())
  return False
 matte=np.ones((H,W),U);under=[]
 q=sc.render(n,expose)
 base=q if not under else under[0]
 return base,q,matte
def field(v,q,base,mask,n):
 # Work in transmitted colour units. Reject high-contrast discontinuities
 # such as the edge of a moving finger or airborne spark.
 light=U(area(v,DIM))-U(area(q,DIM))
 background=U(area(base,DIM))
 alpha=area(mask,DIM)
 relief=cv.dilate(alpha,np.ones((3,3),np.uint8))-cv.erode(alpha,np.ones((3,3),np.uint8))
 u=fade(alpha,.25,.98)*(1.-.95*fade(relief,.02,.39))
 # Edge transmittance can change rapidly during one exposure. Meter only the
 # interior where the moving type is out of the way.
 u*=1./(1.+(np.mean(abs(light),axis=2)/(32. if n<4379 else 25.))**2)
 u*=1.-.8*fade(np.amax(abs(light),axis=2),41.,89.)
 d=light/np.maximum(alpha[:,:,None],.62)
 def average(im,w,rad):
  w0=blur(area(w,MESH),rad)
  shade=blur(area(im*w[:,:,None],MESH),rad)
  return shade/(w0[:,:,None]+.002),w0
 est,wt=average(d,u,.76)
 reject=np.mean(abs(d-up(est,DIM)),axis=2)
 u2=u/(1.+(reject/13.)**2)
 spread,wt=average(d,u2,1.68)
 near,wt=average(d,u2,.51)
 shade=spread+(near-spread)*fade(wt,.04,.48)[:,:,None]
 plate,k0=average(background,u,.8)
 # Suppress broad spill into an entirely unmeasured area. The estimated
 # field is clipped conservatively to avoid printing letter afterimages.
 fadeout=fade(blur(wt,.96),.008,.054)
 maximum=85. if n<4379 else 62.
 shade=np.clip(shade,-maximum,maximum)*fadeout[:,:,None]
 nearweight=fade(np.mean(abs(shade),2),.14,1.35)
 shade*=nearweight[:,:,None]
 mag=1.04*np.maximum(shade/np.maximum(255.-plate,19.),-shade/np.maximum(plate,19.)).max(2)
 mag=unit0(mag*1.11+.005)
 mag*=fade(np.mean(abs(shade),2),.12,.8)
 # Preserve premultiplied energy through the final interpolation.
 col=plate+shade/np.maximum(mag[:,:,None],.005)
 col=np.clip(col,1.,254.)
 a=clip(up(mag,(320,180)))
 out=up(col*mag[:,:,None],(320,180))/np.maximum(a[:,:,None],.0002)
 return cv.copyMakeBorder(paint(out,a),2,2,2,2,cv.BORDER_REPLICATE),shade
def unit0(a):return np.clip(a,0.,.67)
def pass0(start,last,tag):
 sc=scene(['draft'])
 p=Plan();rows=[];start_time=time.monotonic();stats=[]
 snapshots={4328,4353,4375,4376,4377,4378,4394,4417,4427,4438,4450,4467,4470,4492,4502,4503,4516,4518,4520}
 for n,ref in grab(samples(range(start,last+1))):
  a,b,m=prepress(sc,n)
  pack,meter=field(ref,b,a,m,n)
  name=('A' if n<4376 else 'B' if n<4417 else 'C')+'.Light.Filter.'+str(n)
  p.expose(name,save(name,pack,auto=False),12.96,n,n+1 if n+1 in HOLD else n,-9.5,-9.5,s=6.,role='diffusion')
  q=a.copy()
  draw(q,pack,[-9.5,-265.5,6.,1.,0.],0)
  for item,k in sc.byframe[n]:
   if item['z']>=13:draw(q,textures.get(item['file']),k,0)
  err=cv.absdiff(q,ref)
  before=cv.absdiff(b,ref).mean();after=err.mean()
  if n in snapshots:
   # Only reduced error plots and measurements remain in review.
   dump('lighting'+str(n),np.hstack([block(im,n,484) for im in [u8(U(err)*3.),u8(127.+3.*up(meter))]]))
   put(QA/f'exposed{n}.png',q)
  stats.append((n,before,after))
  if len(stats)%4==1 or n==last:print(n,'mae',round(before,4),round(after,4),'s',round(time.monotonic()-start_time,2),flush=True)
  rows.append(meter)
 np.savez_compressed(D/(tag+'.npz'),light=np.stack(rows),frames=np.asarray(stats)[:,0].astype('int32'))
 np.savetxt(str(QA/(tag+'.csv')),stats,delimiter=',',fmt='%.6f')
 print('Light',np.round(np.mean(stats,axis=0),4),flush=True)
 p.finish(tag)
if __name__=='__main__':pass0(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
