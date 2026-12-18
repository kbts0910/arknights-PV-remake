"""Two small-print rails. Registration and reconstruction from shared letter masks."""
from art import *
def stamp(v):
 y=v[:,:,1].astype(U)
 a=clip((y-167.)/53.)
 return a
def ochre(v):
 y=v.astype(U);r=y[:,:,2];g=y[:,:,1];b=y[:,:,0]
 return fade(r-b,34,78)*fade(r,161,206)
def muted(v):
 # Right hand repeat is in warm grey over both very light and very dark material.
 a=np.maximum.reduce([np.abs(v[:,:,2].astype(U)-169),np.abs(v[:,:,1].astype(U)-153),np.abs(v[:,:,0].astype(U)-138)])
 return fade(a,64,16)
def match(im,seed,right,n):
 first=n<1402
 orange=n<1331 or n in [1402,1403]
 l=1514 if right else 27
 r=1920 if right else 446
 v=im[514:558,l:r]
 if orange:q=ochre(v)
 elif right:q=muted(v)
 else:q=stamp(v)
 # Compensate for smearing: outline and dense field determine the same location.
 y=seed.astype(U)
 score=cv.matchTemplate(q,y,cv.TM_CCOEFF_NORMED)
 _,peak,_,(x,t)=cv.minMaxLoc(score)
 def refine(a,b,c):return .5*(a-c)/min(a+c-2*b,-.0002)
 u=x+refine(*score[t,x-1:x+2]) if 0<x<score.shape[1]-1 else x
 z=t+refine(*score[t-1:t+2,x]) if 0<t<score.shape[0]-1 else t
 dense=q[t:t+y.shape[0],x:x+y.shape[1]]
 return l+u,514+z,peak,float(dense.mean())
def cues():
 pieces=dict(grab([1335,1431,1432]))
 a=stamp(pieces[1335][524:546,142:361])
 b=stamp(pieces[1431][524:546,126:338])
 # Restrict the lower edge of the stamp to its baseline, rejecting ornaments.
 for q in (a,b):q[:2]=0;q[20:]=0
 rows=[]
 for n,v in grab(SPAN):
  seed=a if n<1402 else b
  rows.append([n,*match(v,seed,False,n),*match(v,seed,True,n)])
 np.savetxt(str(QA/'rails.csv'),rows,fmt='%.5f',delimiter=',',header='n,lx,ly,ls,ld,rx,ry,rs,rd')
def estimate():
 data=np.loadtxt(str(QA/'rails.csv'),delimiter=',')
 sam={0:[],1:[],2:[]}
 for n,v in grab([q for q in SPAN if (1335<=q<=1398 or 1406<=q<=1470) and q%2==1]):
  side=0 if n<1402 else 1
  a,b=219 if side==0 else 212,22
  for k in (1,5):
   r=data[n-1327];x,y=r[k:k+2]
   w=U([[1.,0.,x],[0.,1.,y]])
   sample=warp(v,w,(a,b),True,cv.INTER_CUBIC)
   if k==5:q=muted(sample)
   else:
    q=stamp(sample)
    if not side:
     w[1,2]-=38.
     q0=stamp(warp(v,w,(146,24),True,cv.INTER_CUBIC))
     sam[2].append(q0)
   sam[side].append(q)
 out={}
 for i,plates in sam.items():
  med=np.median(plates,axis=0)
  lo=np.percentile(plates,29,axis=0)
  art=clip((med*.83+lo*.17-.13)*1.39)
  art[:1]=0;art[-1:]=0
  if i==2:art[:,141:]=0
  out[i]=art.astype(U)
 dump('small_master',np.vstack([u8(out[0]*255),np.pad(u8(out[1]*255),[(0,0),(0,7)]),np.pad(u8(out[2]*255),[(0,0),(0,73)])]))
 return out,data
def handprint(plan,art,data,i,side):
 # The type is never scaled during its horizontal move. Its edge thickness varies with speed.
 xcol=5 if side==1 else 1
 upshift=38. if i==2 else 0.
 tint=[(218,227,238),(137,154,172)][side]
 ts=[(1327,1327,(86,140,234),0.),(1328,1329,(78,142,244),1.),(1330,1330,(144,187,230),.48),
   (1331,1338,tint,.44),(1339,1349,tint,.18),(1350,1383,tint,-.05),(1384,1394,tint,.13),(1395,1401,tint,.43)]
 if i==1:
  ts=[(1402,1402,(83,151,238),.82),(1403,1403,(146,189,239) if not side else (118,160,217),.55),
      (1404,1414,tint,.38),(1415,1424,tint,.16),(1425,1453,tint,-.08),(1454,1466,tint,.12),(1467,1476,tint,.36)]
 for n,m,col,bold in ts:
  token=['A','B','Verse'][i]+('_R' if side else '_L')
  tag='P26_'+token+'_%04d'%n
  src=np.pad(art,5)
  stroke=(cv.dilate(src,np.ones((1,3),'uint8'))-src)
  k=clip(src+stroke*bold)
  # Slight scatter and a soft dark edge around the pale letters.
  rng=np.random.default_rng(55+n+side)
  a=clip(k*(1.+rng.normal(.015,.146,k.shape)))
  if bold<.55:a*=1.-.46*(rng.random(a.shape)<.113)
  base=blur(a.astype(U),1.75)*(.29 if not side else .105)
  opacity=base+a*(1.-base)
  rgb=(U(col)*a[:,:,None]+U([77,66,62])*base[:,:,None]*(1-a[:,:,None]))/np.maximum(opacity[:,:,None],.0001)
  ref=save(tag,paint(rgb,opacity))
  keys=[]
  for q in range(n,m+1):
   x,y=data[q-1327,xcol:xcol+2]
   if q in HOLD:x,y=data[q-1328,xcol:xcol+2]
   keys.append(key(q,x-5,y-5-upshift))
  plan.place(tag,ref,24.+.07*i+.02*side,keys)
def captions():
 p=Plan()
 art,data=estimate()
 for i in [0,1,2]:
  for j in range(1 if i==2 else 2):handprint(p,art[i],data,i,j)
 p.finish('captions')
if __name__=='__main__':
 import sys
 if '--reuse' not in sys.argv:cues()
 captions()
