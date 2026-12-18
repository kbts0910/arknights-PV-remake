"""Modelled low-angle bronze, with the hand, face and reflected light detached."""
from planes import *
from air import glow
def bronze(j):return place(j,'bronze')
def clouds(j):return Scene([place(j,'ceiling')/'layers.json',glow(j)/'layers.json'])
def copper(rig,n,pic,sky):
 j=rig.j
 guide=rig.bronze(n)
 x,y,r,b=bbox(guide>.02,21)
 roi=np.s_[y:b,x:r]
 shape=guide[roi]
 src=pic[roi];bg=sky[roi]
 # Two projected shells keep the skin solid and the anti-aliased edge
 # free to deform locally. Remove the sky from the semi-transparent paint.
 width=11 if j else 19
 core=c.erode(shape,np.ones((width,width),'uint8'))
 support=blur(c.dilate(shape,np.ones((width+5,width+5),'uint8')),1.35)
 v=src.astype('float32')-bg
 back=bg.astype('float32')
 energy=np.max(np.abs(v),axis=2)
 least=np.max(np.maximum(v/(256.-back),-v/(1.+back)),axis=2)
 shell=np.maximum(least,fade(energy,5.,58.))*fade(energy,2.5,8.)
 a=np.maximum(core,shell*support)
 # End the coat well behind the crenellations, leaving just the gauntlet
 # above the top edge as the camera descends into the second dissolve.
 if j:
  curb=rig.curb(n)[roi]
  line=(curb>.5).argmax(axis=0)
  h=np.arange(b-y)[:,None]-line[None]
  p=fade(h,9.,2.)
  a*=p
  a*=np.maximum(fade(h,-.2,-3.7),blur(shape,.7))
 ink=cut(a,src,bg)
 if j:
  # Extend the shadow below the rail instead of carrying the facade on
  # the leggings. The source beyond this edge belongs to a nearer plane.
  yy,xx=np.where((h>=2)&(ink[:,:,3]>0))
  at=np.clip(line[xx]-2,0,len(ink)-1)
  ink[yy,xx,:3]=src[at,xx,:3]
  ink[ink[:,:,3]==0,:3]=0
 return ink,x,y

def shine(st,rig,n,end,ink,x,y):
 # Separate the glancing torchlight from the diffuse bronze. Geometry
 # follows the projection, while the heat pulse can still be dimmed.
 zones=([('Fire',66,[677,198,760,-140,936,-166,944,350,784,433,663,377]),
         ('Light',65,[355,307,409,206,605,259,569,422,520,418,463,404,373,434])],
        [('Fire',66,[367,-45,511,-102,513,135,402,172,344,116]),
         ('Light',65,[212,109,242,67,337,47,357,141,335,178,275,177,218,187])])[rig.j]
 for key,z,pts in zones:
  area=plate(rig,n,pts)-np.float32([x,y])
  l,t=np.maximum(0,np.floor(area.min(0)-9).astype(int))
  r,b=np.minimum((ink.shape[1],ink.shape[0]),np.ceil(area.max(0)+9).astype(int))
  if r<=l or b<=t:continue
  local=ink[t:b,l:r]
  orig=local[:,:,:3].copy()
  p=orig.astype('float32')
  glow=fade(p[:,:,1],102.,178.)*fade(p[:,:,2],186.,236.)
  glow*=poly(area,4.,(b-t,r-l),(l,t))
  glow*=local[:,:,3]==255
  # Subtract the warm lobe only. Its colour is restored by the separate
  # straight-alpha reflection above the entire assembly.
  med=u8(p*(1.-glow[:,:,None]*np.float32([.43,.39,.19])))
  local[:,:,:3]=med
  spec=mattecut(orig,med,1.,3.,.005)
  stamp(st,kind(rig.j)+key+'_'+str(n),spec,z,n,end,x+l,y+t)
def sculpture(st,rig,n,end,pic,sky):
 ink,x,y=copper(rig,n,pic,sky)
 shine(st,rig,n,end,ink,x,y)
 block=Cuts(st,n,end,ink,kind(rig.j),(x,y))
 for name,z,pts in panels(rig.j):
  q=plate(rig,n,pts) if pts else None
  block.cut(name,z,q,.8 if rig.j else 1.32)
def prepare(j,subset=None,folder=None):
 if folder is None:folder=bronze(j)
 st=stack(folder,*extent(j))
 rig=Rig(j)
 ceiling=clouds(j)
 for n,end,pic in shots(rig,0,subset):
  sky=ceiling.render(n)
  sculpture(st,rig,n,end,pic,sky)
  if n%10==0:print('bronze',j,n,len(st.layers),flush=True)
 st.dump()
 return st
def palace(j,wall=True,bronze_folder=None):
 if bronze_folder is None:
  bronze_folder=D/'relief' if j and (D/'relief/layers.json').exists() else bronze(j)
 layers=[place(j,'ceiling'),glow(j),bronze_folder]
 if wall and j:layers.append(D/'rampart')
 return Scene([f/'layers.json' for f in layers])
def examine(j,folder=None,subset=None,out='Cast'):
 rig=Rig(j)
 group=palace(j,True,folder)
 a,b=clean(j)
 if subset is None:subset=[a,(a+REF[j])//2,REF[j],(b+REF[j])//2,b]
 board=[]
 for n,src in frames(subset):
  pic=group.render(n);diff=c.absdiff(pic,src)
  inside=rig.bronze(n)>.01
  outside=c.dilate(inside.astype('uint8'),np.ones((9,9),'uint8'))>0
  ring=outside&(c.erode(inside.astype('uint8'),np.ones((9,9),'uint8'))<1)
  print('cast',n,'MAE',np.round(diff.mean(),3),'actor',np.round(diff[inside].mean(0),3),'edge',np.round(np.percentile(diff[:,:,1][ring],[50,95,99.8]),2),flush=True)
  sl=np.s_[:595,841:1351] if j else np.s_[:,635:1535]
  board.append(np.hstack([pic[sl],u8(6.*diff[sl])]))
 save(R/(out+str(j)+'.jpg'),np.vstack(board))
if __name__=='__main__':
 for j in (0,1):
  prepare(j)
  examine(j,bronze(j))
