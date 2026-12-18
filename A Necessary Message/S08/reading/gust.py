"""A sharp snow sheet slows and stops. The near gust continues diagonally."""
from glow import *
from parallax import TRACKS
A=D/'snow'
ORIGIN=(286,265)
SZ=(2636,1280)
def move(n,lane):
 t=age(n)
 if lane==0:
  a=min(t,age(3211))
  return -.8008*a,.467*a+.676*t
 return -2.637*t,1.71*t

def back(n,j):
 x,y=move(n,j)
 return np.float32([[1,0,ORIGIN[0]-x],[0,1,ORIGIN[1]-y]])
def mapto(im,n,j):
 return c.warpAffine(im,back(n,j),SZ,flags=c.INTER_LINEAR)
def mapfrom(im,n,j):
 return c.warpAffine(im,back(n,j),(1920,816),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP)
def atlas():
 p=Paper()
 press=Press()
 sums=[np.zeros(SZ[::-1]+(3,),'float32') for _ in (0,1)]
 ids=[3062,3065,3068,3072,3076,3081,3086,3090,3094,3099,3105,3111,3117,3123,3128,3134,3139,3144,3146,3152,3157,3162,3167,3171,3176,3181,3186,3192,3197,3203,3209,3214,3220,3226,3232,3238,3244,3250,3256,3262,3267,3273,3279,3282]
 for n,b in frames(ids):
  raw=p.base(n)
  d=c.subtract(b[:,:,1],raw[:,:,1])
  good=press.covered(n)==0
  good[:,:800]&=gate(n)==0
  # Snow is emissive against the blue and charcoal washes. Measure only
  # bright strokes, plus their density and clean view count.
  amp=unit(d/np.maximum(28.,238.-raw[:,:,1].astype('float32')))
  amp=np.maximum(.0,amp-.012)
  q=np.float32(np.dstack((good,(d>13)&good,amp*good)))
  for j in (0,1):sums[j]+=mapto(q,n,j)
  if n%10==0:print(n,flush=True)
 for j in (0,1):
  v,hits,amp=c.split(sums[j])
  ratio=hits/np.maximum(1.,v)
  strength=amp/np.maximum(v,1.)
  # Short missing portions of a blurred streak are bridged by the wider
  # envelope. The sharper snow uses a narrower support.
  x=(ratio>.23)&(hits>2.5)&(strength>.05)
  x|=(ratio>.22)&(strength>.16)&(hits>1.15)
  count,idx,stats,cent=c.connectedComponentsWithStats(c.dilate(np.uint8(x),np.ones((5,5),'uint8')))
  ids=np.argsort(stats[:,4])[::-1]
  report=[]
  for i in ids[1:]:
   x0,y0,w,h,area=stats[i]
   if area<39:continue
   support=idx[y0:y0+h,x0:x0+w]==i
   peak=np.max(strength[y0:y0+h,x0:x0+w][support])
   if peak<.075 and area<250:continue
   report.append([i,x0-ORIGIN[0],y0-ORIGIN[1],w,h,area,peak])
  print(j,len(report),flush=True)
  selected=np.isin(idx,np.int32(report)[:,0])
  support=np.uint8(selected)*255
  save(R/('Lane%d.png'%j),support)
  atlas=u8(np.dstack([strength,ratio*.65,ratio*.4])*255.*selected[:,:,None])
  for k,(_,x,y,w,h,area,peak) in enumerate(report):
   px=x+ORIGIN[0];py=y+ORIGIN[1]
   c.putText(atlas,str(k),(px+2,py-4),0,.64,(68,144,251),1,c.LINE_AA)
  save(R/('Lane%d.jpg'%j),atlas)
  np.savetxt(R/('Lane%d.csv'%j),report,delimiter=',',fmt='%.4f',header='id,x,y,w,h,area,opacity',comments='')
if __name__=='__main__':atlas()
