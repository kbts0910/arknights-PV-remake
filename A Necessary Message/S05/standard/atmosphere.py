"""Moving veils of smoke, ash, and the small sparks floating across the ring."""
from halo import *
import json
CINDERS=D/'wind'
def curve(n,knots):
 return float(np.interp(hold(n),[k[0] for k in knots],[k[1] for k in knots]))
def field(n,w=480,h=204):
 # The local black level is 8. A second veil enters behind the shaft at the
 # ignition, almost invisible until the expanding front of the cloth catches it.
 y,x=np.indices((h,w),dtype='float32')
 x*=1920/w;y*=816/h
 t=hold(n)-1821
 def cloud(cx,cy,sx,sy,skew=0):
  return np.exp(-.5*((x-cx)**2/sx**2+(y-cy-(x-cx)*skew)**2/sy**2))
 lift=curve(n,[(1821,0.),(1823,.28),(1829,.86),(1834,.98),(1841,.54),(1849,.03),(1857,.115),(1863,.44),(1878,.77),(1892,.38),(1897,.25)])
 body=curve(n,[(1821,.0),(1829,.7),(1841,.82),(1856,.8),(1858,2.25),(1860,7.1),(1862,11.6),(1871,12.),(1886,13.2),(1896,13.8),(1897,14.)])
 bump=curve(n,[(1821,.0),(1857,0.),(1862,5.5),(1871,6.2),(1881,7.0),(1894,8.1),(1897,8.9)])
 up=curve(n,[(1821,.0),(1856,0.),(1859,36.),(1862,5.),(1878,0.),(1891,0.),(1896,7.),(1897,54.)])
 south=curve(n,[(1821,0.),(1829,2.),(1843,.7),(1856,0.),(1865,7.7),(1878,6.2),(1890,3.),(1897,.6)])
 fan=curve(n,[(1821,4.),(1841,7.),(1849,-16.),(1862,-5.),(1870,0.),(1884,17.),(1893,29.),(1897,6.)])
 glow=body*(.68*cloud(1610+fan,244+up,221,47,-.012)+.54*cloud(1534,323+up,398,145))
 glow+=bump*(.72*cloud(128.,171+up,141,35,.18)+.67*cloud(260.,301.+up,301,198,.1))
 glow+=south*cloud(1554+fan*2,794.-max(0,t-35)*1.7,310,104,.18)
 glow+=lift*(2.4*cloud(1415-3*min(23,t),754-5*t,260,123,-.12)+1.04*cloud(1172,439.-t,630,211))
 # Independently advected low-contrast strands in the dense smoke above.
 q=x*.023+y*.048-.087*t
 strands=.28*np.cos(q)+.24*np.cos(.58*q-.14*t)+.33*np.sin(.81*q-.021*y)
 glow*=1.+.123*strands
 return u8(8.+glow)
def seed(n,b,home):
 # Measure disjoint sparks only. Broad illumination and all letterforms are
 # excluded so their silhouettes cannot move with the ash.
 ratio=hold(n)-1821
 x,a=readpole(n)
 f=field(n)
 floor=c.resize(f,(1920,816),interpolation=c.INTER_LINEAR).astype('float32')
 warm=b[:,:,2].astype('float32')-floor
 density=(warm>22.).astype('uint8')
 mid=density[:,FX:FX+FW]
 mid[home>.17]=0
 for i,(l,h) in enumerate(CROPS):
  if n>=ONSET[i]:density[386:430,l:h]=0
 yaxis=np.arange(816)
 line=x+np.tan(a)*(yaxis-250)
 # Avoid the tiny grains reflected on the pole.
 for j,col in enumerate(np.rint(line).astype('int32')):density[j,max(0,col-46):max(0,col+46)]=0
 wide=c.resize(density.astype('float32'),(64,34),interpolation=c.INTER_AREA)
 near=c.resize(c.GaussianBlur(wide,(5,5),1.2),(1920,816))
 count,labels,stats,cent=c.connectedComponentsWithStats(density)
 out=[]
 for i in range(1,count):
  xx,yy,w,h,m=stats[i];tx,ty=cent[i]
  if m<2 or m>232 or w>23 or h>25 or min(w,h)<.27*max(w,h):continue
  floorpix=float(floor[int(ty),int(tx)])
  if near[int(ty),int(tx)]>.018:continue
  inshape=labels[yy:yy+h,xx:xx+w]==i
  colors=b[yy:yy+h,xx:xx+w][inshape]
  color=np.maximum(np.percentile(colors,91,0)-floorpix,0.)
  if color.max()<26.:continue
  out.append([round(float(tx),3),round(float(ty),3),int(w),int(h),*np.rint(color).astype(int).tolist()])
 return out
def draw(points,n):
 buf=np.zeros((816,1920,4),'uint8')
 glow=np.zeros((816,1920,3),'float32')
 for tx,ty,w,h,b,g,r in points:
  radius=max(3,int(max(w,h)*1.7))
  top=max(0,int(ty)-radius);bottom=min(816,int(ty)+radius+1)
  left=max(0,int(tx)-radius);right=min(1920,int(tx)+radius+1)
  y,x=np.indices((bottom-top,right-left),dtype='float32')
  U=x+left-tx;V=y+top-ty
  dist=(U+.14*V)**2/max(.84,w*.232)**2+V**2/max(.85,h*.232)**2
  alpha=.83*np.exp(-.49*dist)+.23*np.exp(-.165*dist)
  glow[top:bottom,left:right]+=alpha[:,:,None]*np.float32([b,g,r])
 mask=unit(glow.max(axis=2)/123.)
 buf[:,:,3]=u8(mask*255)
 buf[:,:,:3]=u8(8.+glow/np.maximum(mask[:,:,None],.015))
 buf[buf[:,:,3]==0]=0
 return buf
def build():
 home=read(R/'perimeter.png').astype('float32')/255.
 st=Stack(CINDERS,1821,B,0,(1920,1080))
 table={}
 for n,b in active(range(A,B+1)):
  if hold(n)!=n:continue
  stop=n+int(hold(n+1)==n)
  f=field(n)
  st.still('Breath'+str(n),c.cvtColor(f,c.COLOR_GRAY2BGR),2,n,stop,0,132,s=4.)
  seeds=seed(n,b,home)
  table[n]=seeds
  if not seeds:continue
  image=draw(seeds,n)
  u,v,w,h=c.boundingRect(image[:,:,3])
  if w>0 and h>0:
   st.still('Stardust'+str(n),image[v:v+h,u:u+w],157,n,stop,u,v+132)
  if n%8==0:print(n,len(seeds),flush=True)
 (R/'sparks.json').write_text(json.dumps(table),encoding='utf8')
 st.dump('atmosphere.json')
 print(len(st.layers),'atmosphere tracks',sum(len(q) for q in table.values()),'individual glints')
if __name__=='__main__':build()
