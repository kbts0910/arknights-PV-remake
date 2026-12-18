"""Lens calibration. Measure only blur-circle strength, six tonal stops
and the colour of the incident light on a coarse grid.

No reference pixels, image residuals or direct patches are used by the player.
"""
from camera import *
import time
sys.path.insert(0,str(PROJECT))
from S06.mural.player import compose
LOW=(960,408)
CELLS=(96,41)
LAMPS=(24,12)
STOPS=[0,41,92,151,209,255]
def refocus(n,a,b):
 # Compare details above and below the local lens frequency. A hard line displaced
 # by a few pixels still has a strong high-frequency footprint on both images.
 x=gray(a).astype(U);y=gray(b).astype(U)
 def boxes(q):return area(cv.blur(q,(14,14)),CELLS)
 def detail(z):
  return boxes(abs(z-blur(z,1.9)))+.26*boxes(abs(z-blur(z,.76)))
 ex=detail(x);ey=detail(y)
 near=blur(x,4.21);far=blur(x,7.51)
 e0=boxes(abs(y-x));e1=boxes(abs(y-near));e2=boxes(abs(y-far))
 signal=boxes(abs(x-near))
 confidence=fade(signal,1.65,6.)*fade(ex,.93,3.05)
 soft=fade((ey+.18)/(ex+.18),.675,.159)
 merit=fade((e0-np.minimum(e1,e2))/(signal+.32),-.075,.54)
 focus=confidence*soft*(.24+.76*merit)
 if n>=2316:focus*=.76
 if n in (2257,2258,2259,2260):focus*=.37
 focus=cv.dilate(focus,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))
 focus=clip((blur(focus,.79)-.082)*1.21)
 deep=fade(e1-e2,-1.4,2.4)
 return np.dstack([focus,blur(deep,.91)])
def apply_soft(a,field):
 f=up(field,LOW);z=clip(f[:,:,0]);w=clip(f[:,:,1])
 s=blur(a,3.9).astype(U)
 y=blur(a,7.51).astype(U)
 return u8(a+z[:,:,None]*(s+w[:,:,None]*(y-s)-a))
def curve(a,b):
 # Each channel is remapped at fixed density stops. Reject hard edges, clipped
 # highlights and local print occlusions in the calibration discs.
 m=area(a,(320,136));q=area(b,(320,136))
 high=abs(gray(m).astype(U)-gray(blur(m,1.42)))
 delta=q.astype(U)-m
 out=[]
 for channel in range(3):
  x=m[:,:,channel].astype(U)
  diff=delta[:,:,channel]
  votes=(high<9.)&(abs(diff)<34.)
  values=[]
  for j,k in enumerate(STOPS):
   ok=votes&(abs(x-k)<(25 if j in [0,5] else 28))
   count=ok.sum()
   shift=float(np.median(diff[ok])) if count>80 else 0.
   limit=12. if j<5 else 4.
   values.append(np.clip(shift,-limit,limit)*min(1.,count/580.))
  out.append(values)
 return U(out)
def grade(a,shifts):
 x=np.arange(256,dtype=U)
 lut=u8(np.stack([x+np.interp(x,STOPS,row) for row in shifts],axis=1)[None,:,:])
 return cv.LUT(a,lut)
def lamp(a,b):
 # Coarse warm/cool incident light. Prevent the grid from following an edge.
 x=a.astype(U);d=b.astype(U)-x
 weight=clip(1.-(np.mean(abs(d),axis=2)/49.)**1.62)
 y=gray(a).astype(U)
 weight*=.3+.7*fade(abs(y-blur(y,5.)),38.,6.)
 residual=np.clip(d,-18.,24.)
 q=area(residual*weight[:,:,None],LAMPS)
 w=area(weight,LAMPS)
 return blur(q,.56)/np.maximum(.21,blur(w,.56))[:,:,None]
def estimate(n,v):
 under,_=compose(n)
 g=area(under[132:948],LOW)
 pic=area(v[132:948],LOW)
 f=refocus(n,g,pic)
 p=apply_soft(g,f)
 c=curve(p,pic)
 t=grade(p,c)
 lamps=lamp(t,pic)
 err=[np.mean(cv.absdiff(u,pic)) for u in [g,p,t,u8(t+up(lamps,LOW))]]
 return f,c,lamps,err
def calibrate(k,start,end):
 marks=[];curves=[];lamps=[];errors=[];t0=time.perf_counter()
 for n,v in grab(range(start,end+1)):
  if n in HOLD and marks:
   f,c,l,e=marks[-1],curves[-1],lamps[-1],errors[-1][1:]
  else:f,c,l,e=estimate(n,v)
  marks.append(f);curves.append(c);lamps.append(l);errors.append([n,*e])
  if n==start or n==end or n%10==0:
   print(n,'strength',round(float(f[:,:,0].mean()),3),'before_after',np.round([e[0],e[-1]],2),'time',round(time.perf_counter()-t0,2),flush=True)
  if n==ref(k):
   a,b=cv.split(f)
   dump(k+'_lens',cv.applyColorMap(u8(up(a,(960,410))*255),cv.COLORMAP_TURBO))
 np.savez_compressed(str(QA/('lens_'+k+'_'+str(start)+'.npz')),ns=np.arange(start,end+1),disc=U(marks),curve=U(curves),lamps=U(lamps),err=U(errors))
def merge():
 rows={}
 for f in sorted(QA.glob('lens_*_*.npz')):
  data=np.load(str(f))
  for n,d,c,l,e in zip(data['ns'],data['disc'],data['curve'],data['lamps'],data['err']):
   rows[int(n)]=[d,c,l,e]
 valid=range(2147,2394)
 assert set(rows)>=set(valid),sorted(set(valid)-set(rows))
 final=[];prev=[]
 for n in SPAN:
  if n in HOLD:
   final.append(final[-1]);continue
  k=shot(n)
  if n>2393:
   d,c,l,e=rows[2392]
   d=d*fade(n,2398.,2393.)
   c=c*fade(n,2414.,2399.)
   l=l*fade(n,2411.,2396.)
   final.append((d,c,l))
   continue
  d,c,l,e=rows[n]
  fadein=n in (2147,2148,2203,2204,2205,2206,2257,2258,2259,2260,2316,2317,2318)
  ds=.79*d;cs=.57*c;ls=.63*l
  nd=.79;nc=.57;nl=.63
  if not fadein:
   for j in (-1,1):
    if n+j in rows and shot(n+j)==k:
     u,v,w,_=rows[n+j]
     ds+=u*.105;cs+=v*.215;ls+=w*.185
     nd+=.105;nc+=.215;nl+=.185
  final.append((ds/nd,cs/nc,ls/nl))
  prev.append(e)
 discs,curves,lights=map(U,zip(*final))
 x=np.arange(256,dtype=U)
 lut=np.array([u8(np.stack([x+np.interp(x,STOPS,row) for row in tone],axis=1)[None,:,:]) for tone in curves])
 np.savez_compressed(str(D/'lens.npz'),disc=u8(discs*255),lights=lights.astype('float16'),lut=lut)
 np.savetxt(str(QA/'lens_scores.csv'),prev,fmt='%.6f',delimiter=',',header='n,before,focus,grade,bounce')
 print('average',np.round(np.mean(np.asarray(prev),axis=0)[1:],3))
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1]=='merge':merge()
 else:
  k=sys.argv[1];start,end,_=SHOTS[k]
  if len(sys.argv)==4:start,end=int(sys.argv[2]),int(sys.argv[3])
  calibrate(k,start,min(end,2393))
