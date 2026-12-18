"""Estimate the aperture, caustic and three-channel exposure in each shot."""
from mesh import *
def probe(k):
 scale=4.
 wh=(480,270)
 low=load(k+'_rough.png')
 valid=load(k+'_valid.png',0)
 ink=[];rims=[];means=[]
 for n,v in grab(interval(k)):
  m=chain(sr(.25,-.375,-.375),local(n),move(*origin(k)),sr(2.,.5,.5))
  proj=warp(low,m,wh)
  count=warp(valid,m,wh)
  pic=area(v,wh)
  mask=openmatte(n,pic)>0
  img=blur(pic,.6).astype(U)
  under=blur(proj,.88).astype(U)
  delta=img-under
  ok=(count>2)&mask
  ok&=np.maximum.reduce([abs(delta[:,:,i]) for i in range(3)])<132
  if k=='Song':
   ok[:85]=0;ok[187:]=0
   ok[:,139:181]=0;ok[:,304:349]=0
   if n>=2393:ok[:,120:280]=0
  if k=='Sight':
   ok[:85]=0
  # Keep exposure off the thick edge of an ink stroke.
  phase=gray(proj).astype(U)
  ok&=abs(phase-blur(phase,1.8))<9.
  ticks=range(8,256,16)
  row=[]
  for l in ticks:
   selected=ok&(abs(phase-l)<=8)
   if np.count_nonzero(selected)>47:
    row.append(np.median(delta[selected],axis=0))
   else:row.append([0.,0.,0.])
  ink.append(row)
  means.append([n,*np.mean(delta[ok],axis=0)])
  rims.append(np.concatenate([area(v[:132],(56,33)),area(v[948:],(56,33))],axis=0))
 np.savez(str(QA/(k+'_tone.npz')),delta=U(ink),mean=U(means),bars=np.asarray(rims))
 ts=np.array(ink)[:,:,1]
 print(k,'delta medians',np.round(np.percentile(ts,[10,50,90],axis=0)[:,1::3],1),flush=True)
 for j in np.argsort(abs(np.asarray(means)[:,2]))[-5:]:
  print(int(means[j][0]),np.round(ts[j,1::3],1))
if __name__=='__main__':
 for k in sys.argv[1:] or SHOTS:probe(k)
