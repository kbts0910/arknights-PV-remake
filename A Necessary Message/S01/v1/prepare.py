"""Reconstruct opening painted layers. The reference is read only by this preparation step."""
from scan import *
import json
root=p/'art'
root.mkdir(exist_ok=True)
layers=[]
def add(name,z,key,art=None,file=None):
 if file is None:
  file=name+'.png'
  if art.ndim==2: art=c.cvtColor(art,c.COLOR_GRAY2BGRA)
  if art.shape[2]==3:art=c.cvtColor(art,c.COLOR_BGR2BGRA)
  assert c.imwrite(str(root/file),art)
 layers.append(dict(name=name,z=z,file='art/'+file,keys=[[int(n),round(float(x),3),round(float(y)+256,3),round(float(s),5),round(float(a),4)] for n,x,y,s,a in key]))
def still(a,b,x=0,y=0):return [(a,x,y,1,1),(b,x,y,1,1)]
def alpha(im,m):return np.dstack((im,np.clip(m*255,0,255).astype('uint8')))
def smooth(x):return np.clip(x,0.,1.)
def lift(img,thr=223,base=190):
 g=c.cvtColor(img,c.COLOR_BGR2GRAY).astype(float)
 return alpha(img,smooth((thr-g)/(thr-base)))
def zoom(x):return np.interp(x,[57,100,142,190,225],[.896,.937,1,1.074,1.126])
def mainpos(n):
 s=zoom(n)
 dx=np.interp(n,[57,100,142,190,225],[226,115,0,-159,-278])
 dy=np.interp(n,[57,100,142,190,225],[-78,-44,0,55,96])
 return dx+430*(1-s),dy+120*(1-s),s
def fpos(n):
 dt=n-342
 return 1-.00046*dt,-1.38*dt-.0015*dt*dt,-.035*dt
def getpose(im,n):
 if n<225:
  xp=int(np.interp(n,[57,100,142,170,200,224],[1928,1796,1677,1600,1540,1475]))
  yp=int(152+.47*(n-142));rx,ry=71,68
 else:
  xp=int(np.interp(n,[225,260,300,350],[1017,1075,1140,1225]))
  yp=int(244-.43*(n-225));rx,ry=98,105
 l=max(0,xp-rx)
 patch=c.cvtColor(im[max(0,yp-ry):yp+ry,l:xp+rx],c.COLOR_BGR2GRAY)
 if n<100:patch=c.convertScaleAbs(patch,alpha=1/max(.06,(n-57)/43))
 yy,xx=np.nonzero(patch<(132 if n>=225 else 128))
 if len(yy)<90:return None
 return np.median(xx)+l,np.median(yy)+yp-ry
K={};motion={}
A=[112,120,126,132,144,150,156,162,168,174]
B=[236,240,244,252,256,260,268,272,284,300,304,332,340,348]
for n,im in readframes(84,352):
 if n in [100,142,210,342,245,253,276,310,330,171]+A+B:K[n]=im.copy()
 if 88<=n<=220 or 231<=n<=350:
  pos=getpose(im,n)
  if pos:motion[n]=pos
# Far field. Three hand-keyed survey frames supply clean paint outside the central view.
def untitled(im):
 mask=np.zeros(im.shape[:2],np.uint8)
 sub=im[229:337,860:1057]
 mask[229:337,860:1057]=np.where((sub[:,:,1].astype(float)<175)|(sub[:,:,2].astype(float)-sub[:,:,1]>13),255,0)
 return c.inpaint(im,c.dilate(mask,np.ones((6,6),np.uint8)),7,c.INPAINT_TELEA)
Y,X=np.mgrid[-159:764,-450:2440].astype('float32')
rng=np.random.default_rng(42)
def paper(h,w):
 tile=K[342][322:551,59:638]
 return c.copyMakeBorder(tile,0,max(0,h-len(tile)),0,max(0,w-tile.shape[1]),c.BORDER_REFLECT_101)[:h,:w].copy()
field=paper(*X.shape)
for n in [100,210,142]:
 im=untitled(K[n])
 dx,dy,s=mainpos(n)
 xx=X*s+dx;yy=Y*s+dy
 # Keep the sky and the rocks separate from the distant traveller and branches
 q=smooth(np.minimum.reduce([(xx-14)/75,(1910-xx)/95,(yy-3)/56,(559-yy)/52]))
 q*=smooth((1585-xx+(yy-275)*.94-2*(n-142))/85+smooth((yy-250)/80))
 q*=smooth((np.maximum(yy-243,1370-xx-(n-142)*2))/55)
 uv=c.remap(im,xx.astype("float32"),yy.astype("float32"),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 field=(q[:,:,None]*uv+(1-q[:,:,None])*field).astype('uint8')
# separation of atmospheric light from foreground
k=[]
for n in [56,100,142,190,225,233]:
 dx,dy,s=mainpos(n)
 k.append((n,dx-450*s,dy-159*s,s,1))
add('A01_Ridge',1,k,field)
# Lone tree and swords
tree=K[210][0:289,1555:1870].copy()
tree[:,:19]=224
tree[-6:]=224
blade=K[142][129:240,1428:1536]
for title,z,base,n0,x,y in [('A02_Swords',2,blade,142,1428,129),('A03_Branches',3,tree,210,1555,0)]:
 m=[]
 for n in [56,100,142,175,210,233]:
  dt=n-n0
  m.append((n,x-2.19*dt,y+.365*dt,1-.00055*dt,1))
 add(title,z,m,lift(base,209,169))
# light drift
yy,xx=np.mgrid[0:560,0:1920].astype('float32')
fog=np.exp(-((xx-957)**2/300000+(yy-244)**2/72000))
add('A05_Halo',5,[(n,0,0,1,a) for n,a in [(56,0),(120,0),(140,.06),(171,.72),(191,.83),(211,.66),(233,.28)]],alpha(np.full((560,1920,3),255,np.uint8),fog))
# recover red ink independent of the snow glare
src=K[142][227:342,852:1068]
g=src[:,:,1].astype(float)
m=smooth((200-g)/198)
m*=smooth((src[:,:,2].astype(float)-g)/28)
ink=np.full_like(src,(10,2,78))
ink[g<20]=src[g<20]
add('A06_Title',6,[(n,852,227,1,a) for n,a in [(67,0),(75,.68),(86,1),(172,1),(186,.81),(200,.5),(212,.18),(220,0)]],alpha(ink,m))
# Side view. Snow, tree, flag, traveller, monument and foreground sword.
side=K[342].copy()
P=paper(560,1920)
for x,y,w,h in [(96,0,514,333),(1090,65,242,243),(788,0,1132,560)]:
 if x==788:break
 mask=smooth(np.minimum.reduce([(xx-x+37)/39,(x+w+37-xx)/39,(yy-y+37)/39,(y+h+37-yy)/39]))[:,:,None]
 side=(side*(1-mask)+P*mask).astype(np.uint8)
q=smooth(np.maximum((xx-1300)/65,(yy-422+(xx-895)*.19)/88)) * smooth((xx-705)/115)
side=(side*(1-q[:,:,None])+P*q[:,:,None]).astype(np.uint8)
add('B01_Paper',10,still(222,362),side)
t=K[342][:340,407:637].copy()
add('B02_Tree',11,[(n,407+(342-n)*.167,0,1,1) for n in [222,362]],lift(t,213,183))
for j,(n,ri) in enumerate(zip(range(222,363,7),([245,253,276,310,330,342]*4))):
 dx=round((342-ri)*.167)
 flag=K[ri][102:292,45+dx:413+dx]
 add('B03_Ribbon_%02d'%j,12,[(i,45+(342-i)*.167,102,1,1) for i in (n,min(n+6,362))],lift(flag,213,183))
def branch(frames,first,last,z):
 ns=[n for n in motion if first-8<=n<=last+2]
 # poses change on threes, camera tracks between exposures
 def pos(n):
  i=min(max(n,ns[0]),ns[-1])
  near=[motion[k] for k in ns if abs(k-i)<=5]
  if not near:near=[motion[min(ns,key=lambda k:abs(k-i))]]
  a,b=np.median(near,axis=0)
  return (a+(n-i)*(-2.7 if first<100 else 1.73),b)
 templates={}
 for n in frames:
  x,y=np.round(motion[n]).astype(int)
  w,h=(58,62) if n<220 else (102,103)
  img=K[n][y-h:y+h,x-w:x+w].copy()
  rgba=lift(img,209,173)
  templates[n]=rgba
  c.imwrite(str(root/f'pose_{n}.png'),rgba)
 for j,start in enumerate(range(first,last+1,3)):
  # timed exposure; vary the return sequence to avoid a mechanical loop
  ri=frames[(j+2*(j//len(frames)))%len(frames)]
  keys=[]
  for n in [start,min(start+2,last)]:
   x,y=pos(n);s=1+(n-ri)*(-.0006 if n<222 else .0004)
   keys.append((n,x-s*w,y-s*h,s,1))
  add(('A04' if first<100 else 'B04')+'_Walker_%02d'%j,z,keys,file=f'pose_{ri}.png')
branch(A,56,230,4)
branch(B,222,362,14)
# split the sword from the uneven ridge silhouette and restore the paper behind it
fg=K[342].copy()
mask=np.zeros_like(xx,np.uint8)
c.fillPoly(mask,[np.array([(1660,206),(1705,180),(1718,91),(1758,94),(1762,172),(1790,190),(1777,228),(1756,234),(1754,451),(1704,452),(1707,233),(1659,238)],np.int32)],255)
blade=c.GaussianBlur(mask,(5,5),1)/255
bg=c.inpaint(fg,c.dilate(mask,np.ones((13,13),np.uint8)),4,c.INPAINT_TELEA)
q=smooth((219-c.cvtColor(bg,c.COLOR_BGR2GRAY).astype(float))/34)
q*=smooth((xx-785)/45)*smooth(np.maximum((xx-1420)/35,(yy-477+(xx-860)*.246)/31))
q*=smooth(np.maximum((1680-xx)/25,(yy-164)/40))
q=np.maximum(q,smooth((xx-961)/250)*smooth((yy-566+(xx-942)*.218)/29))
def cam(x,y,coef):
 arr=[]
 for n in [222,247,270,300,323,342,362]:
  s,dx,dy=fpos(n)
  arr.append((n,x*s+dx*coef+1530*(1-s),y*s+dy,s,1))
 return arr
add('B05_Rocks',15,cam(730,-14,1),alpha(c.copyMakeBorder(bg[:,730:],14,12,0,63,c.BORDER_REFLECT_101),c.copyMakeBorder(q[:,730:],14,12,0,63,c.BORDER_REFLECT_101)))
add('B06_Sword',16,cam(1640,76,1.14),alpha(fg,blade*smooth((225-c.cvtColor(fg,c.COLOR_BGR2GRAY).astype(float))/48))[76:466,1640:1810])
# Loose flecks traced with short, broken strokes along arcing wind paths.
def gust(w,h,seed):
 r=np.random.default_rng(seed)
 ink=np.zeros((h,w,4),np.uint8)
 for i in range(560):
  j=r.normal(.48,.19)
  xx=w*(.17+.55*j)+r.normal(0,17)
  yy=h*(.23+.42*np.sin(2.28*j))+r.normal(0,9)
  if r.random()>.49:xx=w-xx
  col=r.choice([53,103,150,219,238])
  if 10<xx<w-10 and 5<yy<h-10:
   c.line(ink,(int(xx),int(yy)),(int(xx+r.uniform(1,6)),int(yy+r.uniform(-1,4))),(int(col),int(col),int(col),int(r.integers(35,230))),1,c.LINE_AA)
 return ink
for j,(n,x,y,s) in enumerate([(102,1720,32,.72),(118,1560,130,.68),(130,1155,204,.6),(152,1620,11,.6),(190,1405,96,.88),(216,1475,45,.75),(241,1470,100,.86),(274,1460,10,.95),(278,68,99,.9),(296,285,12,.82),(317,1020,132,.77),(331,1550,205,.8),(348,1100,-30,.92)]):
 add(f'Gust_{j:02}',17,[(n-2,x+26,y-13,s,.12),(n,x,y,s,.78),(n+2,x-4,y+1,s,.73),(n+4,x-42,y+13,s,.02)],gust(308,188,88+j))
# Flash and fade to black, composited above the painted planes
add('Flash',18,[(n,0,0,1,a) for n,a in [(217,0),(222,.39),(225,.49),(235,0)]],np.full((560,1920,3),255,np.uint8))
add('Fade',19,[(0,0,0,1,1),(57,0,0,1,1),(100,0,0,1,0)],np.zeros((560,1920,3),np.uint8))
for layer in layers:
 if layer['name'].startswith('B'):
  layer['z']+=0
  if layer['keys'][0][0]<231:
   keys=layer['keys']
   for k in keys:k[4]=round(float(smooth((k[0]-222)/9)),4)
   if keys[-1][0]>231:
    a,b=keys[:2]
    keys.insert(1,[231]+[a[i]+(b[i]-a[i])*(231-a[0])/(b[0]-a[0]) for i in [1,2,3]]+[1])
(p/'scene.json').write_text(json.dumps(dict(layers=layers,end=361,preview=288),indent=1))
print(len(layers),'layers')
