"""Hand-drawn silhouettes, screen-space illumination and exposure keys.

All masks use material coordinates. Every individual part is transformed
through the calibrated perspective before the independent title passes.
"""
from scan import *
@lru_cache(1)
def overlaps():
 vals=np.loadtxt(str(QA/'mix.csv'),delimiter=',')
 return {int(n):float(a) for n,a in vals}
def phase(q,n):
 if q=='B' and n<4379:return overlaps()[n]
 return 1.
def exposure(n,anchors,last):
 i=anchors.index(n)
 start=anchors[i-1] if i else n
 stop=anchors[i+1]-1 if i+1<len(anchors) else last
 if start<n:start+=1
 for k in range(start,stop+1):
  if k>=n:w=1.
  else:
   prev=anchors[i-1]
   w=clip((tick(k)-tick(prev))/float(tick(n)-tick(prev)))
  yield k,float(w)
def manual_paths(defs,q):
 # Trim the rear pieces behind the near contours. A two-pixel underlap
 # covers anti-aliasing when the camera cuts between two zoom levels.
 w,h=dims(q);occupy=np.zeros((h,w),np.uint8)
 rng=np.random.default_rng(15523)
 tintmap=np.zeros((h,w,3),np.uint8)
 parts=[]
 for tag,height,*paths in defs:
  vecs=np.vstack([path(s.lstrip('!')) for s in paths])
  x,y=vecs.min(axis=0);r,b=vecs.max(axis=0)
  l=max(0,int(x)-6);t=max(0,int(y)-6)
  right,bottom=np.minimum((w,h),(int(np.ceil(r))+6,int(np.ceil(b))+6))
  rect=(l,t,right,bottom)
  m=shape(*paths,where=(l,t),size=(right-l,bottom-t),feather=.56)
  top=occupy[box(rect)]
  under=cv.erode(np.uint8(top>242),None,iterations=3)
  matte=u8(m*(1.-blur(U(under),.66))*255.)
  tintmap[box(rect)][(top<128)&(matte>128)]=rng.integers(24,239,3).astype('uint8')
  np.maximum(top,u8(255.*m),top)
  if np.max(matte)<128:raise ValueError('empty '+tag)
  parts.append((tag,height,rect,matte))
 return parts,tintmap,occupy
def placement(q,n,anchors,last,rect):
 l,t,r,b=rect
 seen=False;keys=[]
 for k,w in exposure(n,anchors,last):
  m=local(q,k)
  low=transform([l,t],m);high=transform([r,b],m)
  in_view=(low[0]<1924 and low[1]<1084 and high[0]>-4 and high[1]>-4)
  seen|=in_view
  keys.append(affinekey(k,chain(m,move(l,t)),w*phase(q,k)))
 return keys if seen else []
def commit(plan,q,parts,plate,n,anchors,last):
 for tag,z,rect,alpha in parts:
  keys=placement(q,n,anchors,last,rect)
  if not keys:continue
  px=plate[box(rect)]
  ref=save(q+'.'+tag+'.'+str(n),np.dstack([px,alpha]))
  name='%s.%s.%d'%(q,tag,n)
  plan.place(name,ref,z+anchors.index(n)*.00065,keys,role=tag.split('.')[0].lower(),piece=tag,shot=q,light=n)
def diagnostic(defs,q,plate,filename):
 parts,tintmap,cov=manual_paths(defs,q)
 im=cv.addWeighted(plate,.47,tintmap,.53,0.)
 im[cov<128]=np.array([248,0,249],np.uint8)
 dump(filename,im)
 print(q,len(parts),'pieces. Unassigned.',np.sum(cov<220),flush=True)
 if np.any(cov<128):
  stats=cv.connectedComponentsWithStats(np.uint8(cov<128),8)[2][1:]
  print([row.tolist() for row in stats if row[-1]>24][:12],flush=True)
 return parts
def wave(v,amount):
 if isinstance(amount,(int,float)):sigma_x=sigma_y=float(amount)
 else:sigma_x,sigma_y=amount
 if max(sigma_x,sigma_y)<.28:return v
 return cv.GaussianBlur(v,(0,0),max(.21,sigma_x),sigmaY=max(.21,sigma_y))
def fit_light(pred,source,allow,cell=(54,30)):
 # Fit a sparse colour light field using clean, quiet parts of each
 # printing plate. Large changes in small areas are deliberately not
 # included. Moving glints and lettering have separate layers.
 wh=(640,360)
 t=area(source,wh).astype(U);p=area(pred,wh).astype(U)
 d=t-p
 weight=area(U(allow),wh)
 size=np.mean(abs(d),axis=2)
 # Robust low-pass shading, not a pixel residual.
 weight/=1.+(size/35.)**2
 k=fade(gray(p),30.,210.)
 target=[]
 for selector in (1.-k,k):
  local=weight*(.52+.48*selector)
  tone=area(d*local[:,:,None],cell)
  density=area(local,cell)
  near=blur(tone,1.18)/(blur(density,1.18)[:,:,None]+.002)
  far=blur(tone,3.7)/(blur(density,3.7)[:,:,None]+.002)
  w=fade(blur(density,1.18),.02,.17)[:,:,None]
  short=near*w+far*(1.-w)
  mix=fade(density,.15,.55)[:,:,None]
  fitted=tone/(density+.001)[:,:,None]
  grid0=short+(fitted-short)*mix*.23
  target.append(blur(grid0,.56))
 return target
def adjust(plate,q,n,source,allow,focus=.0,strength=1.,cell=(54,30)):
 m=local(q,n)
 w,h=dims(q)
 pred=warp(plate,m,SIZE,False,cv.INTER_LINEAR)
 k0,k1=fit_light(wave(pred,focus),source,allow,cell)
 gh,gw=k0.shape[:2]
 # Light field nodes sample native pixels at the center of each cell.
 u=chain(move(-.5,-.5),np.diag([gw/W,gh/H,1.]),move(.5,.5),m)
 out=plate.copy()
 for j in range(0,h,192):
  img=plate[j:j+192]
  field=chain(u,move(0,j))
  def lighting(k):
   return warp(k,field,(w,img.shape[0]),True,cv.INTER_CUBIC,cv.BORDER_REPLICATE)
  dark=lighting(k0);bright=lighting(k1)
  weights=fade(U(gray(img)),30.,210.)[:,:,None]
  out[j:j+192]=u8(U(img)+strength*(dark+(bright-dark)*weights))
 return wave(out,np.array(focus)/m[0,0] if np.ndim(focus) else float(focus)/m[0,0])
