"""Build dissolves from independent incoming and outgoing multiplane scenes."""
from grade import *
from Studio.layers import rect
def deck(k):return place(k,'mix')
def pixelbox(im,pose):
 x,y,s,alpha,angle=pose
 y+=124.
 H,W=im.shape[:2]
 if abs(s-1.)<1.e-6 and abs(angle)<1.e-5 and abs(x-round(x))+abs(y-round(y))<.001:
  xx,yy=round(x),round(y)
  l,t=max(0,xx),max(0,yy)
  r,b=min(1920,xx+W),min(816,yy+H)
  if l>=r or t>=b:return None
  p=im[t-yy:b-yy,l-xx:r-xx]
 else:
  M,lo,hi=rect(im,x,y,s,angle)
  l,t=np.maximum(0,lo)
  r,b=np.minimum([1920,816],hi)
  if l>=r or t>=b:return None
  M[:,2]-=[l,t]
  edge=c.BORDER_CONSTANT if im.shape[2]==4 else c.BORDER_REPLICATE
  p=c.warpAffine(im,M,(r-l,b-t),flags=c.INTER_LINEAR,borderMode=edge)
 if p.shape[2]==3:p=c.cvtColor(p,c.COLOR_BGR2BGRA)
 return l,t,r,b,p
def placepiece(st,n,name,ink,z,l,t):
 # The broad colour-mesh backing can span the aperture. Cut it into two
 # editable projected fields. Every other patch stays local to its object.
 if ink.shape[1]==1920 and ink.shape[0]==816:
  for title,x0,x1 in [('West',0,960),('East',960,1920)]:
   stamp(st,name+title+'_'+str(n),ink[:,x0:x1],z,n,n,l+x0,t)
 else:stamp(st,name+'_'+str(n),ink,z,n,n,l,t)
def dissolve(st,n,outgoing,incoming):
 back=outgoing.render(n)
 front=incoming.render(n)
 scale,shift,goal=response_frame(n,back,front)
 uncovered=np.ones((816,1920),'float32')
 for obj,pose in reversed(incoming.byframe[n]):
  if pose[3]<=.0001:continue
  raster=pixelbox(textures.get(obj['file']),pose)
  if raster is None:continue
  l,t,r,b,patch=raster
  sl=np.s_[t:b,l:r]
  # Preserve the visible share of every incoming layer. Giving each
  # layer an identical opacity would darken the wall under the lamps.
  remaining=uncovered[sl]
  mask=patch[:,:,3].astype('float32')*(pose[3]/255.)
  trans=scale[sl]
  alpha=trans*remaining*mask/np.maximum(.0001,1.-trans*(1.-remaining))
  remaining*=1.-mask
  if not np.any(alpha>.003):continue
  x0,y0,x1,y1=bbox(alpha>.00198,1)
  local=np.s_[y0:y1,x0:x1]
  value=u8(patch[local][:,:,:3].astype('float32')+shift[sl][local])
  ink=np.dstack([value,u8(alpha[local]*255.)])
  ink[ink[:,:,3]==0,:3]=0
  name='Dissolve'+obj['name'].split('_')[0]
  placepiece(st,n,name,ink,100+obj['z'],l+x0,t+y0)
 return goal
def build(k):
 left,right=scenes(k)
 lo,hi=exposures(k)
 st=stack(deck(k),lo,hi)
 for n in range(lo,hi+1):
  goal=dissolve(st,n,left,right)
  print('mixed',n,len(st.layers),flush=True)
 st.dump()
def examine(k):
 left,right=scenes(k)
 incoming=Scene([deck(k)/'layers.json'])
 lo,hi=exposures(k)
 boards=[]
 for n,reference in frames(range(lo,hi+1)):
  prev=left.render(n)
  actual=under(incoming,n,prev.copy())
  designed=u8(colour(n,prev,right.render(n),np.clip(lookup(n)*knobs()['exposure'],0.,1.)))
  diff=c.absdiff(actual,reference)
  print('dissolve',n,'MAE',np.round(diff.mean(axis=(0,1)),2),'layer roundoff',round(c.absdiff(designed,actual).mean(),3),flush=True)
  boards.append(fit(np.hstack([reference,actual,u8(diff*4.)]),.288))
 save(R/('DissolveProof%d.jpg'%k),np.vstack(boards))
if __name__=='__main__':
 for k in (0,1):
  if len(sys.argv)>1 and str(k) not in sys.argv:continue
  build(k);examine(k)
