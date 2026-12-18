"""Check which particles sit in front of the lettering, and which belong to the painted surface."""
from retouch import *
from mesh import rectify
def base(k,n,img):
 m=where(n,k,*origin(k))
 b=rectify(n,warp(img,m,SIZE,border=cv.BORDER_REPLICATE))
 if focus(n):b=blur(b,focus(n))
 if k=='Song' and n>=2317:
  t=np.interp(n,[2317,2320,2322,2327,2331,2336,2342,2346],[1.,.99,.87,.46,.28,.114,.048,0.])
  b=mix(b,U([234.,249.,255.]),.87*t*(gray(b).astype(U)/255.)**1.32)
 return b
def point(n,b,v):
 v=cv.cvtColor(v,cv.COLOR_BGR2GRAY)
 b=cv.cvtColor(b,cv.COLOR_BGR2GRAY)
 e=blur(v,2.6).astype(U)-blur(b,2.6)
 e[:134]=0;e[946:]=0
 a=np.maximum(e,0)
 cnt,lab,rc,_=cv.connectedComponentsWithStats(np.uint8(a>34))
 results=[]
 for j in np.argsort(-rc[1:,4])+1:
  x,y,w,h,s=rc[j]
  if s<89:break
  if w<10 or h<10:continue
  p=e[y:y+h,x:x+w]
  results.append([n,x,y,w,h,s,np.max(p),np.mean(p)])
 tint=np.dstack([np.maximum(-e,0),np.maximum(e,0)*.55,np.maximum(e,0)])
 show=u8(.23*v[:,:,None]+1.45*tint)
 return show,results
def evaluate(k):
 st=interval(k);img=load(k+'_clean.png');tiles=[];rows=[]
 ns=sorted([st[0],st[1],st[6],st[13],st[23],st[31],st[-12],st[-2]])
 for n,v in grab(ns):
  t,q=point(n,base(k,n,img),v)
  tiles.append(block(t[132:948],str(n),540))
  rows.extend(q)
 dump(k+'_motion',np.vstack([np.hstack(tiles[i:i+2]) for i in range(0,len(tiles),2)]))
 np.savetxt(str(QA/(k+'_motion.csv')),rows,delimiter=',',fmt='%.3f',header='n,left,top,w,h,pixels,peak,avg')
 print(k,len(rows),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:] or SHOTS:evaluate(k)
