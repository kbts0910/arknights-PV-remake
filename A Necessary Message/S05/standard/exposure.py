"""Calibrate the flash of light at the top, lens radius and blue falloff."""
from motion import *
HOLDS=[1734,1758,1783,1807,1832,1856,1880]
def hold(n):return n-1 if n in HOLDS else n
def moves():
 raw=np.loadtxt(R/'travel.csv',delimiter=',')
 table={}
 for n,s,x,y,count,err,dy,*_ in raw:
  n=int(n)
  if n<=1720:dx,dy=1.06,39.51-1.089*(n-1716)
  elif n>=1800:dx,dy=-1.21,-30.35-.74*(n-1800-int(n>=1807))
  else:dx=x+(s-1)*810
  if n in HOLDS:dx,dy=table[n-1]
  table[n]=(dx,dy)
 return table
def points(n):return motion[n]
motion=moves() if (R/'travel.csv').is_file() else {}
def translate(im,dx,dy,w=1920,h=1080,k=c.INTER_CUBIC):
 return c.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(w,h),flags=k,borderMode=c.BORDER_REFLECT)
def exposure():
 base=shot(REF)
 use=np.zeros((1080,1920),'uint8')
 for x1,x2,y1,y2 in [(30,1891,190,379),(472,922,380,859),(1423,1900,596,906),(24,350,687,729),(1100,1790,650,716)]:
  use[y1:y2,x1:x2]=1
 y,x=np.where(use[::4,::4]);x*=4;y*=4
 k=len(y)//512*512
 y,x=y[:k],x[:k]
 A=base[y,x].astype('float32')
 radii=[0,.5,.7,.9,1.1,1.35,1.6,1.95,2.4,3.15,4.,5.,6.,7.5,9.5,11.5,14.,17.,20.,24.,28.,32.]
 blurred=[]
 for r in radii:
  if r<.1:im=base
  else:
   z=round(max(1,r*.36))
   half=fit(base,1/z)
   filtered=c.GaussianBlur(half,(0,0),r/z)
   im=c.resize(filtered,(1920,1080))
  blurred.append(im[y,x,1].astype('float32'))
 blurred=np.array(blurred)
 def curve(t,q):
  channels=[]
  for j in range(3):
   idx=np.minimum(t[:,j].astype(int)//8,31)
   lut=np.bincount(idx,weights=q[:,j],minlength=32)/np.maximum(1,np.bincount(idx,minlength=32))
   channels.append(lut)
  return np.array(channels)
 stats=[];profiles={}
 for n,b in grab(range(1716,1815),False):
  u,v=points(n)
  Y=c.remap(b,np.float32(x+u).reshape(-1,512),np.float32(y+v).reshape(-1,512),c.INTER_LINEAR).reshape(-1,3).astype('float32')
  if n<=1730:
   e=np.mean((blurred-Y[:,1])**2,axis=1)**.5
   row=[n,radii[int(e.argmin())],e.min()]
   print('sigma',*row,flush=True)
  else:row=[n,0,0]
  # Linear transform, with separate black and white points per channel.
  T=np.column_stack([A,np.ones(len(A))])
  M=np.linalg.lstsq(T,Y,rcond=None)[0]
  mae=np.mean(abs(Y-T@M),axis=0)
  profile=curve(A,Y)
  profiles[n]=profile
  est=np.column_stack([np.interp(A[:,k],np.arange(32)*8+4,profile[k]) for k in range(3)])
  stats.append([*row,*Y.mean(0),*Y.std(0),*mae,*np.mean(abs(Y-est),axis=0),*M.flatten()])
 np.savetxt(R/'tone.csv',stats,delimiter=',',fmt='%.7f')
 np.savez(R/'curves.npz',**{str(n):t for n,t in profiles.items()})
if __name__=='__main__':exposure()
