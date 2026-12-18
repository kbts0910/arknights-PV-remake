"""On a 16 x 8 grid fit warm/cool light sweeps. The field contains no linework."""
from .drift import *
def light(n):
 y=132;h=816
 bg,ref=field(n,(0,y,1920,h))
 if n>1701:bg=soften(bg,circle(n))
 # Ignore all moving material and the narrow edges in a robust estimate.
 gate=visibility(n,bg,ref)
 g=c.cvtColor(bg,c.COLOR_BGR2GRAY)
 grad=c.morphologyEx(g,c.MORPH_GRADIENT,np.ones((5,5),'uint8')).astype('float32')
 gate*=unit((90-grad)/76.)
 d=ref.astype('float32')-bg
 v=np.max(abs(d),2)
 gate*=unit((62.-v)/43.)
 if n==1584:gate=unit(gate+.08)
 data=np.dstack([bg*gate[:,:,None],gate[:,:,None]*d,gate])
 a=c.resize(data,(16,8),interpolation=c.INTER_AREA)
 a=c.GaussianBlur(a,(0,0),.79)
 b=a[:,:,:3]/np.maximum(.01,a[:,:,6:])
 delta=a[:,:,3:6]/np.maximum(.035,a[:,:,6:])
 # Give lifted highlights enough room in the straight-alpha colour space.
 b=c.resize(b,(244,106),interpolation=c.INTER_CUBIC)
 d=c.resize(delta,(244,106),interpolation=c.INTER_CUBIC)
 weight=np.where(d>=0,d/np.maximum(38,255.-b),-d/np.maximum(b,38)).max(2)
 weight=np.clip(weight*1.185,0,.285)
 ink=b+d/np.maximum(weight[:,:,None],1/255.)
 return u8(np.dstack([ink,weight*255.])),float(d.min()),float(d.max())
def build():
 s=Stack(D/'light',1477,1715,0,(1920,1080))
 lights=[]
 for a,b,jump in [(1477,1530,7),(1530,1584,7),(1584,1585,1),(1585,1644,6),(1644,1716,6)]:
  tags=sorted(set([*range(a,b,jump),b-1]))
  for i,n in enumerate(tags):
   post=tags[i+1] if i+1<len(tags) else b-1
   pre=tags[i-1] if i>0 else a
   art,low,high=light(n)
   lights.append([n,low,high])
   path=[]
   for v in sorted(set([pre,n,post])):
    path.append([v,-16,116,8,1. if v==n else 0.,0.])
   s.track(f'P_Light_{n}',art,41+i*.001,path)
   print(n,round(low,2),round(high,2),flush=True)
 s.dump()
 np.savetxt(R/'luma.csv',lights,fmt='%i,%.3f,%.3f')
if __name__=='__main__':build()
