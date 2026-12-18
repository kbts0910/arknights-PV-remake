"""Trace the moving headline in ink space. Collect its opaque outlines apart from the two rails."""
from check import *
from lens import *
# Right hand insets and left hand swashes overlap the loose hair only briefly.
WORDS={'One':(1333,1409,0,833,1367),'Blade':(1353,1409,1092,1920,1379),
       'The':(1426,1476,0,777,1445),'Earth':(1429,1476,835,1920,1449)}
TOP,END=415,668
def raster(ly,n,rect):
 l,t,r,b=rect
 k=np.asarray(ly['keys']).T
 x,y,s,a,d=[np.interp(n,k[0],row) for row in k[1:]]
 u=cv.getRotationMatrix2D((0.,0.),d,s);u[:,2]=[x-l,y+256-t]
 return warp(asset(ly['file']),u,(r-l,b-t)),a
def stage(layers,n,clean):
 fg=frames(layers,n)
 rect=(0,TOP,1920,END)
 v=matrix(n,ORIGIN)
 v[1,2]-=TOP
 bg=warp(clean,v,(W,END-TOP)).astype(U)
 rail=np.zeros(bg.shape[:2],U)
 for ly in fg:
  tex,amt=raster(ly,n,rect)
  a=tex[:,:,3].astype(U)*float(amt/255.)
  if ly['z']<20:bg+=a[:,:,None]*(tex[:,:,:3]-bg)
  else:rail=np.maximum(rail,a.astype(U))
 return bg.astype(U),rail
def active(n):
 return [k for k,v in WORDS.items() if v[0]<=n<=v[1]]
def silhouette(canvas,ref,rail,c):
 p=ref-U(c);q=ref-canvas
 cden=np.sum(p*p,axis=2)
 a=clip(np.sum(p*q,axis=2)/np.maximum(130.,cden))
 clear=fade(cden,1900,10500)
 a*=fade(ref[:,:,1]-canvas[:,:,1],3.,16.)
 a*=fade(cden,125.,2950.)
 return a.astype(U),clear.astype(U)
def data():
 a=load('clean.png')
 layers=collect(['screen','petal','captions'])
 colors={};stack={k:[] for k in WORDS}
 for n,v in grab([i for i in SPAN if active(i)]):
  bg,rail=stage(layers,n,a)
  for k in active(n):
   fn,en,l,r,ad=WORDS[k]
   u=v[TOP:END,l:r].astype(U)
   b=bg[:,l:r];h=rail[:,l:r]
   m=(b[:,:,1]>115)&(u[:,:,1]<82)&(h<.10)
   c=U([53.,39.,31.])
   if m.sum()>150:c=np.percentile(u[m],17,axis=0).astype(U)
   al,cert=silhouette(u,b,h,c)
   al[h>.4]=0
   q=np.where(al>.65)
   if len(q[0]):L,R,T,B=l+q[1].min(),l+q[1].max(),TOP+q[0].min(),TOP+q[0].max()
   else:L=R=T=B=0
   colors[(n,k)]=[n,list(WORDS).index(k),*c,int(m.sum()),L,R,T,B,int(al.sum()),int(np.sum(al>.73))]
   stack[k].append(u8(255*al))
 np.savetxt(str(QA/'headline.csv'),list(colors.values()),delimiter=',',fmt='%.4f',header='n,row,b,g,r,px,x1,x2,y1,y2,density,dark')
 for k,s in stack.items():
  s=np.asarray(s)
  np.savez_compressed(str(QA/(k+'.npz')),a=s)
  q=WORDS[k][4]-WORDS[k][0]
  ii=[0,2,4,7,12,q,min(q+10,len(s)-4),len(s)-2]
  dump('letters_'+k,np.vstack([area(s[j],(472,150)) for j in ii]))
if __name__=='__main__':data()
