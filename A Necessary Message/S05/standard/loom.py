"""Expose each painted material from the animated flag as an editable cel."""
from cloth import *
from Studio.layers import Scene
def add(st,title,ref,z,n,tile,x0=0,y0=0):
 assert tile.shape[2]==4
 x,y,w,h=c.boundingRect(np.uint8(tile[:,:,3]>3))
 if w<2 or h<2:return
 part=tile[y:y+h,x:x+w].copy()
 part[part[:,:,3]<3]=0
 path=save(ref/(title+str(n)+'.png'),part)
 st.still(title+str(n),path,z,n,n+int(hold(n+1)==n),x+x0,y+y0+132)
def tail(clean,body,n):
 # A detached patch of the weft exits the right edge of the frame.
 x=1240
 rgb=clean[:,x:].astype('float32')
 b,g,r=c.split(rgb)
 matte=unit((r-b-1.)/9.)*unit((r-12.)/29.)
 matte*=unit((XX[:,x:]-1344.)/78.)*(1.-body[:,x:])
 # Keep the red scatter in a dedicated card. The grey breeze is in atmosphere.
 return plate(rgb,matte)
def build():
 st=Stack(LOOM,A,B,0,(1920,1080))
 if not (R/'perimeter.png').is_file():model()
 home=read(R/'perimeter.png').astype('float32')/255.
 samples=[]
 for n,img in active(range(1823,B+1)):
  if hold(n)!=n:continue
  clean,ring=isolate(n,img,home)
  add(st,'PyreRing',BACK,134,n,ring,FX)
  alpha=woodcut(n,clean)
  if n>=1848:add(st,'LinenAsh',LOOM/'ash',36,n,tail(clean,alpha,n),1240)
  symbol,origin=mark(n,clean,alpha)
  if symbol is not None:add(st,'StandardGold',LOOM/'emblem',51,n,symbol,*origin)
  ground=plate(clean[:,:1636],alpha[:,:1636])
  add(st,'StandardRed',LOOM/'cloth',43,n,ground)
  if n%4==0:print(n,len(st.layers),flush=True)
  if n in [1845,1854,1862,1867,1877,1886,1897]:
   def dark(a):
    return u8(8.+(a[:,:,:3].astype('float32')-8.)*a[:,:,3:]/255.)
   blank=np.full((816,966,3),8,'uint8')
   if symbol is not None:
    x,y=origin;x-=420
    blank[y:y+symbol.shape[0],x:x+symbol.shape[1]]=dark(symbol)
   row=np.hstack([dark(ground),blank,dark(ring)])
   samples.append(fit(row,.32))
 st.dump('flag.json')
 save(R/'FabricRooms.jpg',np.vstack(samples))
 print('loom',len(st.layers),'cel keys',flush=True)
if __name__=='__main__':build()
