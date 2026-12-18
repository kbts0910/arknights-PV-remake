"""Find the camera independently of scratches, falling paper and screen typography."""
from lens import *
def allowed(k):
 mask=np.zeros((1080,1920),'uint8')
 mask[148:932,12:1908]=255
 bands={
  'Hilt':[(224,257,510,947),(560,482,1898,580),(141,617,224,947)],
  'Silk':[(67,159,480,913),(8,493,1320,581),(1603,144,1920,909)],
  'Sight':[(155,283,1650,506),(664,169,1310,364),(540,497,1316,590),(917,381,992,863)],
  'Song':[(0,130,1920,316),(548,685,1403,951),(626,267,684,805),(1244,292,1311,839),(637,336,1311,398),(85,270,659,468),(1249,234,1757,479)]}
 for l,t,r,b in bands[k]:mask[t:b,l:r]=0
 return mask
def guess(k,n):
 taps,p={
  'Hilt':([2147,2148,2154,2176,2195,2202,2203,2204],[[1,-60,330],[1,-73,181],[1,-31,78],[1,0,0],[1,-120,-13],[1,-291,-19],[1,-440,-15],[1,-873,26]]),
  'Silk':([2205,2209,2218,2233,2241,2254,2258],[[1,505,-91],[1,330,-49],[1,148,-5],[1,0,0],[1,-45,7],[1,-286,8],[1,-655,12]]),
  'Sight':([2259,2262,2266,2287,2304,2314,2315],[[1.119,70,7],[1.040,59,2],[1.017,44,1],[1,0,0],[.982,9,10],[.937,43,30],[.92,55,43]]),
  'Song':([2316,2317,2318,2319,2323,2327,2340,2360,2391,2404,2415],[[1.868,-839,-455],[1.449,-424,-240],[1.328,-306,-172],[1.264,-255,-140],[1.182,-168,-96],[1.115,-109,-59],[1.048,-46,-25],[1,0,0],[.953,48,19],[.94,64,27],[.92,80,38]])
 }[k]
 return [np.interp(n,taps,a) for a in np.asarray(p).T]
def contrast(v):
 q=area(v,(240,135)).astype(U)
 p=blur(q,.83)-blur(q,3.6)
 p=np.clip(p,-44.,44.)
 p[:17]=0;p[-17:]=0
 return p
def zooms(k,n):
 if k in ['Hilt','Silk']:return [1.]
 s,left,top=guess(k,n)
 if k=='Song':
  if n==2316:return [1.868]
  if n in [2317,2318]:return np.arange(s-.126,s+.128,.014)
  if n<2330:return np.arange(s-.061,s+.065,.011)
  return np.arange(s-.038,s+.04,.011)
 if n<2263:return np.arange(s-.126,s+.142,.013)
 if n>=2313:return np.arange(s-.051,s+.05,.010)
 return np.arange(s-.024,s+.025,.008)
def coarse(a,b,k,n):
 candidates=[]
 approx,x,y=guess(k,n)
 for s in zooms(k,n):
  h,w=np.int32(np.rint([135*s,240*s]))
  q=cv.resize(a,(w,h),interpolation=cv.INTER_LINEAR)
  xs=x+972.*(approx-s);ys=y+540.*(approx-s)
  r=500. if k in ['Hilt','Silk'] or n<2263 else 167.
  t0=int(np.floor((ys-r)/8));l0=int(np.floor((xs-r)/8))
  w0=w+int(np.ceil(2.*r/8));h0=h+int(np.ceil(2.*r/8))
  probe=warp(b,move(-l0,-t0),(w0,h0))
  z=cv.matchTemplate(probe,q,cv.TM_CCORR)
  _,v,_,(i,j)=cv.minMaxLoc(z)
  confidence=v/(s**1.17)
  candidates.append((float(confidence),s,(i+l0)*8.,(j+t0)*8.))
 score,s,x,y=max(candidates)
 return sr(s,x,y),score
def anchors(k,v):
 ok=allowed(k)
 pts=[]
 for j in range(5):
  for i in range(10):
   window=np.zeros_like(ok)
   sl=np.s_[130+j*164:130+(j+1)*164,i*192:(i+1)*192]
   window[sl]=ok[sl]
   a=cv.goodFeaturesToTrack(v,43,.00076,8,mask=window,blockSize=7)
   if a is not None:pts.extend(a.reshape(-1,2))
 return U(pts)
def tracking(v):
 # Local contrast registration tolerates the bright flash in the pullback.
 q=v.astype(U)
 p=up(blur(area(q,(288,162)),2.4))
 return u8(123.+(q-p)*.85+(q-125.)*.29)
def refine(base,points,target,seed,limit=24.,kernel=29):
 visible=inside(transform(points,seed),(13,146,1906,934))
 p=points[visible]
 if len(p)<15:return seed,np.zeros((0,6)),[0.,100.,100.,0.]
 src=warp(target,seed,SIZE,True,cv.INTER_LINEAR)
 q,ok,err=cv.calcOpticalFlowPyrLK(base,src,p,None,winSize=(kernel,kernel),maxLevel=2,criteria=(3,18,.009))
 e=err.ravel();valid=(ok.ravel()>0)&(e<limit)
 p=p[valid];q=q[valid];e=e[valid]
 if len(p)<8:return seed,np.zeros((0,6)),[0.,100.,100.,0.]
 measured=transform(q,seed)
 broad,select=fit(p,measured,4.8)
 residual=np.linalg.norm(transform(p,broad)-measured,axis=1)
 close=residual<2.1
 if close.sum()>22:
  m,_=fit(p[close],measured[close],2.7)
 else:m=broad
 rem=measured-transform(p,m)
 dist=np.linalg.norm(rem,axis=1)
 good=dist<3.5
 k=np.count_nonzero(good)
 if k<7:return seed,np.zeros((0,6)),[0.,100.,100.,0.]
 readings=np.column_stack([p,rem,e,dist])
 return m,readings,[k,np.median(dist[good]),np.median(dist),len(p)]
def measure(k,start,end):
 seed=ref(k)
 vi=gray(frame(seed));base=tracking(vi)
 points=anchors(k,vi)
 print(k,'anchors',len(points),flush=True)
 a=contrast(vi)
 a*=area(allowed(k),(240,135)).astype(U)/255.
 rows=[];residuals={}
 for n,v in grab(range(start,end+1)):
  g=gray(v);z,value=coarse(a,contrast(g),k,n)
  initial=parts(z)
  if n==seed:m=np.eye(2,3);r=np.zeros((1,6));stats=[len(points),0.,0.,len(points)]
  else:
   q=tracking(g)
   m,r,stats=refine(base,points,q,z)
   if stats[0]<125:
    u,r2,stats2=refine(base,points,q,m,42.,43)
    if stats2[0]>stats[0]:m,r,stats=u,r2,stats2
  row=[n,*parts(m),*stats,*initial,value]
  rows.append(row)
  residuals[str(n)]=r.astype(U)
  if n%7==0 or stats[0]<130 or n in [start,end]:print(n,np.round(row[1:8],3),np.round(initial[:3],1),flush=True)
 tag=k+('_'+str(start) if start!=SHOTS[k][0] or end!=SHOTS[k][1] else '')
 np.savetxt(str(QA/('camera_'+tag+'.csv')),rows,delimiter=',',fmt='%.8f',header='n,s,x,y,a,hits,median,all,count,coarseS,coarseX,coarseY,unused,score')
 np.savez(str(QA/('flow_'+tag+'.npz')),**residuals)
if __name__=='__main__':
 k=sys.argv[1];a,b,_=SHOTS[k]
 if len(sys.argv)==4:a,b=int(sys.argv[2]),int(sys.argv[3])
 measure(k,a,b)
