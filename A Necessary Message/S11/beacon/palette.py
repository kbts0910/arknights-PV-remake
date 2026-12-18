"""Local colour keys, ink pressure and soft-cut mattes, in active canvas coordinates."""
from study import *

def blur(a,s):
 if s<.1:return a
 if s<=7:return c.GaussianBlur(a,(0,0),s)
 q=min(max(1,min(a.shape[:2])//2),int(s/3+.99))
 x=fit(a,1/q)
 return c.resize(c.GaussianBlur(x,(0,0),s/q),(a.shape[1],a.shape[0]),interpolation=c.INTER_LINEAR)

def fade(x,lo,hi):
 v=unit((x-lo)/(hi-lo))
 return v*v*(3-2*v)

def poly(pts,soft=0,sz=(816,1920),offset=(0,0)):
 m=np.zeros(sz,np.uint8)
 v=np.rint(np.array(pts).reshape(-1,2)-np.float32(offset)).astype('int32')
 c.fillPoly(m,[v],255,c.LINE_AA)
 return blur(m.astype('float32')/255.,soft)

def curve(pts,steps=8):
 # Cubic cardinal spline with a handle on either side of a corner.
 p=np.array(pts,'float32').reshape(-1,2)
 r=np.hstack([np.roll(p,1,axis=0),p,np.roll(p,-1,axis=0),np.roll(p,-2,axis=0)]).reshape(-1,4,2)
 v0,v1,v2,v3=(r[:,j,None] for j in range(4))
 t=np.linspace(0,1,steps,endpoint=False,dtype='float32')[None,:,None]
 return (.5*(2*v1+(-v0+v2)*t+(2*v0-5*v1+4*v2-v3)*t**2+(-v0+3*v1-3*v2+v3)*t**3)).reshape(-1,2)

def tween(keys,n):
 times=sorted(keys)
 j=np.searchsorted(times,n)
 a,b=times[max(0,j-1)],times[min(len(times)-1,j)]
 left,right=np.float32(keys[a]),np.float32(keys[b])
 if n==b or a==b:return right
 return left+(right-left)*((n-a)/(b-a))

def cut(a,src,bg=None,pad=0):
 # Recover straight colour from the estimated underpaint, without carrying
 # any uncovered paper into the animated patch. Alpha is local ink density.
 a=unit(a).astype('float32')
 if bg is not None:
  t=bg.astype('float32')
  src=u8(t+(src.astype('float32')-t)/np.maximum(.025,a)[:,:,None])
 good=a>.002
 rgb=src.copy()
 rgb[~good]=0
 if pad:
  border=~good
  for k in range(pad):
   rgb[border]=c.dilate(rgb,None)[border]
 return np.dstack([rgb,u8(a*255)])

def bbox(mask,pad=0):
 x,y,w,h=c.boundingRect(mask.astype('uint8'))
 return max(0,x-pad),max(0,y-pad),min(mask.shape[1],x+w+pad),min(mask.shape[0],y+h+pad)

def stamp(st,name,img,z,n,stop=None,x=0,y=0,pad=1,alpha=1,scale=1):
 if img.shape[2]==4:
  l,t,r,b=bbox(img[:,:,3],pad)
  if r<=l or b<=t:return None
 else:
  l=t=0;b,r=img.shape[:2]
 return st.still(name,img[t:b,l:r],z,n,n if stop is None else stop,x+l*scale,y+t*scale+132,alpha,scale)

def gaussian(img,s):
 if s<.3:return img
 if img.shape[2]==3:return u8(blur(img,s))
 a=img[:,:,3].astype('float32')/255
 p=blur(img[:,:,:3].astype('float32')*a[:,:,None],s)
 a=blur(a,s)
 return np.dstack([u8(p/np.maximum(a,.001)[:,:,None]),u8(a*255.)])

def restore(src,bg,gate,a,soft=0,suppress=.002,pad=0):
 # Use a geometric gate, then make pigment independent of what lay below.
 # Gate clipping should fade rather than over-saturate the edges.
 a=unit(a)
 if soft:a=blur(a,soft)
 a[a<suppress]=0
 img=cut(a,src,bg,pad)
 img[:,:,3]=u8(img[:,:,3]*gate)
 return img
