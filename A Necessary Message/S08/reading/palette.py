"""Local colour keys, ink pressure and soft-cut mattes, in active canvas coordinates."""
from study import *

def blur(a,s):
 if s<.1:return a
 if s<=7:return c.GaussianBlur(a,(0,0),s)
 q=int(s/3+.99)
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

Y0=-96
H,W=976,1920

def getdy():
 measured=np.loadtxt(R/'camera.csv',delimiter=',',skiprows=1)[:,2]
 # Subpixel vertical move. An empirical correction within 0.12 px accounts
 # for the slight acceleration towards the end of this very slow pan.
 return np.float64([measured[hold(n)-FIRST] for n in range(FIRST,LAST+1)])

def takes(lo=FIRST,hi=LAST):
 for n in range(lo,hi+1):
  if n not in HOLDS:yield n,n+int((n+1) in HOLDS)

def slide(pic,dy,h=816,method=c.INTER_CUBIC):
 return c.warpAffine(pic,np.float32([[1,0,0],[0,1,dy]]),(pic.shape[1],h),flags=method,borderMode=c.BORDER_REPLICATE)

def wirelift(n):
 # Upper knot swaps into frame 3144, as the lower knot leaves.
 t=age(n) if n>=3144 else age(n)-age(FIRST)
 return int(round((.953*t+min(7,.7*t)) if n>=3144 else .957*t))

def gate(n):
 # Geometric exclusion masks for the letterpress independent of the wash.
 lines=[]
 if n<3144:
  lines+=[([119,387,387,717,460,795,545,867,671,877],20),([222,519,398,637,439,528,576,432],4),
   ([357,441,451,410,532,390],14),([428,479,396,708,372,864],23),
   ([351,655,422,749,467,884],69),([213,787,161,732,150,685,172,657,219,656,326,674,391,697],36),
   ([143,751,187,820,310,856,428,880,568,892],20),([279,881,427,715,530,551],24),
   ([425,625,542,511,606,477,603,502,427,734,371,801,339,862],16),
   ([436,712,511,604],28),([723,624,570,788,529,891],13)]
 else:
  lines+=[([147,-12,167,38,199,62,258,114],22),([156,48,169,95,230,120],6),
   ([290,113,409,148,507,160,653,165],31),([244,220,239,180,400,9,389,-36],20),
   ([405,4,362,93,288,195,242,219],14),([417,4,540,179,685,368],18),([433,35,536,157],62),
   ([318,483,493,250,561,136,706,-24],13),([265,550,329,443],10),
   ([385,-33,372,278],15),([313,339,311,621],9),([313,444,313,502],81),
   ([76,748,184,620,245,544],8),([168,634,195,606],34),([547,164,624,95,698,0],20)]
 mask=np.zeros((816,800),'uint8')
 for p,w in lines:
  v=np.int32(p).reshape(-1,2);v[:,1]-=wirelift(n)
  c.polylines(mask,[v],False,255,w,c.LINE_AA)
 return mask
