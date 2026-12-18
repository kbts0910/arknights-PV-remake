from pathlib import Path
import sys, json, copy
HOME=Path(__file__).resolve().parent
TOP=HOME.parents[2]
sys.path.insert(0,str(TOP))
from Studio.source import *
from Studio.layers import Scene,draw,textures
c.setNumThreads(2)
MAN=json.loads((HOME.parent/'layers.json').read_text(encoding='utf-8-sig'))
original=Scene([HOME.parent/'layers.json'],origin=0,h=1080)
parts={o['name']:o for o in MAN['layers']}
def part(n,side):
 o=parts[side+'_'+str(n)]
 return read(TOP/o['file']),int(o['keys'][0][1]),int(o['keys'][0][2])+124

# Wet shoe ink finishing pass. Source rasters are only the existing projected,
# shaded and motion-integrated transparent models. Active coordinates 1920 x 816.
def ease(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def bell(t):return np.exp(-t*t)
def mix(a,b,t):return a+(b-a)*t[...,None]
def remap(a,dx,dy):
 y,x=np.indices(a.shape[:2],dtype='f')
 b=a.astype('f')
 b[:,:,:3]*=b[:,:,3:]/255.
 q=c.remap(b,(x-dx).astype('f'),(y-dy).astype('f'),c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 q[:,:,:3]*=255./np.maximum(1.,q[:,:,3:])
 return q
def key(table,n):
 arr=np.array(table,dtype=float)
 return [float(np.interp(n,arr[:,0],v)) for v in arr[:,1:].T]
# n, centre bottom offset, added roll, corner rounding, lateral drift,
# extent of frost and its glaze. Lower sole only. Outside this support the
# original rocker, pitch, planted heel, motion blur and cuff remain unchanged.
tips={
2419:(-13,0,8,7,74,.50),2420:(5,0,19,3,85,.78),
2421:(21,2,30,-2,97,.92),2422:(21,4,36,-8,101,.98),
2423:(14,1,32,-3,84,.92),2424:(-13,3,8,2,51,.63),
2425:(-5,2,4,0,39,.32),
2441:(21,1,21,5,57,.52),2443:(12,0,19,2,65,.85),
2444:(-23,-7,11,-1,65,.93),2445:(-17,-5,20,0,70,.92),
2446:(-1,2,23,-2,70,.88),2447:(24,-6,34,0,81,.85),
2448:(1,0,18,-8,57,.68),2449:(-3,0,6,-2,43,.25)}
def sole(a,side,n):
 dy,lean,bend,dx,depth,strength=tips[n]
 a=c.copyMakeBorder(a,0,39,0,0,c.BORDER_CONSTANT)
 yp,xp=np.where(a[:,:,3]>100);bot=int(yp.max())
 xx=xp[yp>bot-35];cx=(xx.min()+xx.max())*.5
 radius=max(54.,(xx.max()-xx.min())*.5)
 y,x=np.indices(a.shape[:2],dtype='f')
 u=np.clip((x-cx-dx)/radius,-1.08,1.08)
 # Sink the mould at the middle of the toe and roll the two foreshortened edges.
 shift=dy+lean*u-bend*u**4
 if n==2444:shift+=12*bell((u+.63)/.37)-8*bell((u-.22)/.5)
 if n==2447:shift+=14*bell((u+.26)/.38)
 w=ease((y-bot+160)/129.)
 if side=='L':
  # The upper edge of this projecting boot is seen on a slant.
  yaw=key([(2441,.2),(2443,.7),(2444,1.),(2445,.7),(2446,.28),(2447,0.)],n)[0]
  up=yaw*ease((325.-y)/225.)
 else:up=0.
 a=remap(a,w*(dx-6.*u**3*strength)+9.*up,w*shift+24.*up)
 # The old rubber texture stays on the last. A brushed veil of ice heals the
 # periodic hatching. Dark sole grooves use local coordinates, not a screen tile.
 d=bot-y+shift*w
 t=1 if side=='L' else -1
 grain=u+.30*t*d/radius+.023*np.sin(u*8.+d*.037)+.006*np.cos(57*u+d*.66)
 ink=sum(bell((grain-x0)/.030) for x0 in [-.81,-.48,-.12,.19,.57,.81])
 edge=bell((d-10.)/14.)
 frost=ease((depth+19-d+10*np.cos(7*u)+8*np.sin(25*u+.05*d))/42)*strength
 dark=12*edge+ink*18*ease((d-depth*.38)/22)+10*abs(u)**3
 dark+=4*np.sin(12*grain+.1*d)*np.sin(.03*d+9*u)+3*np.cos(23*u+d*.05)
 dark+=9*bell((d-12.)/19)*np.sin(8*u)
 col=np.array([125,102,73],dtype='f')-dark[:,:,None]
 frost*=.79+.13*edge
 a[:,:,:3]=mix(a[:,:,:3],col,frost)
 return u8(a)
# Measured top and cuff centre, projected radii (diameter), cuff height,
# crossings above the cuff. Each diagonal is a parametric turn around the shin.
shin=[
 (2419,1110,1100,128,93,175,.84,.53,.52),
 (2420,1136,1127,116,86,145,.83,.49,.82),
 (2421,1163,1158,104,84,115,.76,.40,1),
 (2422,1165,1162,96,81,79,.67,.32,1),
 (2423,1165,1159,96,80,42,.65,.34,.92),
 (2438,1008,1002,80,63,82,1.22,.64,.25),
 (2440,982,970,76,65,88,1.19,.62,.65),
 (2441,975,963,76,65,88,1.18,.62,.90),
 (2443,967,954,76,65,88,1.18,.62,1),
 (2444,964,954,76,66,89,1.17,.61,1),
 (2447,963,950,80,70,107,1.16,.63,1),
 (2450,967,952,85,74,142,1.19,.65,1),
 (2454,985,952,98,82,178,1.19,.64,1),
 (2458,992,959,113,87,211,1.18,.66,1),
 (2460,997,963,118,87,222,1.15,.66,1),
 (2461,1005,966,121,89,224,1.14,.66,1),
 (2462,1013,973,123,90,225,1.10,.66,1),
 (2463,1030,995,126,92,230,1.08,.66,1),
 (2464,1047,1015,126,91,227,1.07,.62,1),
 (2465,1060,1032,126,88,223,1.07,.61,1),
 (2467,1077,1048,124,89,217,1.05,.61,1),
 (2468,1093,1065,123,89,210,1.04,.58,1),
 (2469,1104,1082,117,89,192,1.00,.55,.84),
 (2470,1110,1097,107,89,144,.94,.49,.58),
 (2471,1111,1111,102,81,99,.88,.46,.29)]
def lace(a,x,n):
 X0,X1,w0,w1,K,A,B,q=key(shin,n)
 ys,xs=np.where((a[:,:,2].astype(float)-a[:,:,0]>25)&(a[:,:,3]>100))
 if not len(ys):return a
 k=int(ys.max())
 rows=np.arange(k+1,dtype=float)
 widths=[]; mids=[]
 for ri in range(0,max(4,k-12),3):
  pts=np.where(a[ri,:,3]>112)[0]
  if len(pts)==0:continue
  groups=np.split(pts,np.where(np.diff(pts)>6)[0]+1)
  g=max(groups,key=len)
  if len(g)>w0*1.39:continue
  widths.append(len(g));mids.append((ri,x+.5*(g[0]+g[-1])))
 if len(mids)>=4:
  L=np.array(mids)
  slope,xc=np.polyfit(L[:,0],L[:,1],1);slope=np.clip(slope,-.17,.12)
 else:
  xc=x+np.median(xs);slope=0
 # Interpolate the *position*, never dissolve two displaced sets of ribbons.
 if q<1.:
  K=k+q*(K-k)
  X0=xc+q*(X0-xc)
  X1=xc+slope*k+q*(X1-xc-slope*k)
  if widths:w0=np.median(widths)*(1.-q)+w0*q
 y,xx=np.indices(a.shape[:2],dtype='f')
 r=np.clip(y/K,0,1)
 centre=X0+(X1-X0)*r
 width=w0+(w1-w0)*r
 u=(xx+x-centre)/width
 v=(K-y)/w1
 oldcx=xc+slope*(k*r)
 w=ease((K+167.-y)/164.)
 # Reproject the existing cuff and its penumbra with the corrected inclination.
 lateral=ease((K-y+10)/47.)
 shifted=remap(a,(centre-oldcx)*w*(.21+.79*lateral),(K-k)*w*ease((y+10)/max(22.,K))*.64)
 # Preserve the boot crest on the sides. The shin interior gets a fresh wrap.
 shade=3*np.cos(u*5)+5.2*np.sin(u*4)-4*bell((v-.08)/.25)
 skin=np.array([154,176,203],dtype='f')+shade[:,:,None]
 def band(p,z,b):
  d=np.minimum(abs(z),np.minimum(abs(z-p),abs(z+p)))
  return ease((b+.042-d)/.085)
 aa=band(1.24,v-A+1.02*u+.34*u**3,.181)
 za=v-A+1.02*u+.34*u**3
 aa*=ease((1.00-za)/.30)
 bb=band(1.72,v-B-1.20*u-.46*u**3,.194)
 f=np.maximum(aa,bb)
 cloth=np.array([65,47,34],dtype='f')+(5*np.sin(6*u)+3*bb-4*aa)[:,:,None]
 col=mix(skin,cloth,f)
 cutoff=K-7*u-10*u*u
 inside=ease((cutoff+2-y)/5)
 mask=ease((.52-abs(u))/.042)*inside
 # Clip overhanging old ribbon ends while retaining the wings of the boot.
 al=ease((.526-abs(u))/.05)
 bandarea=ease((.66-abs(u))/.085)*inside
 shifted[:,:,:3]=mix(shifted[:,:,:3],col,bandarea)
 fill=shifted[:,:,3].copy()
 shifted[:,:,3]+=bandarea*(255*al-shifted[:,:,3])
 shifted[:,:,3]=np.maximum(shifted[:,:,3],fill*ease((y-K+23.)/20.))
 b=shifted.copy()
 b[:,:,:3]*=b[:,:,3:]/255.
 b=c.GaussianBlur(b,(0,0),1.06 if n>2423 else 1.65)
 b[:,:,:3]*=255./np.maximum(1.,b[:,:,3:])
 shifted=mix(shifted,b,ease((K+24-y)/23))
 return u8(mix(a.astype('f'),shifted,w))

def wash(a,x,y,n,heel):
 Y,X=np.indices(a.shape[:2],dtype='f')
 X=X/.6+x;Y=Y/.6+y
 boot,xx,yy=heel
 yp,xp=np.where(boot[:,:,3]>100);bot=int(yp.max())
 vx=xp[yp>bot-35];cx=xx+(vx.min()+vx.max())*.5
 h=bot+yy
 b=a.astype('f')
 if n<=2425:
  p=key([(2419,.25),(2421,.88),(2422,1.),(2423,.56),(2424,.22),(2425,.0)],n)[0]
  w=p*bell((X-cx)/145)*bell((Y-h-59)/105)
  b=remap(a,0,-.6*22*w)
  b[:,:,3]*=1+.24*w
  dx=(X-cx+10)/76;dy=(Y-h-26)/26
  fog=bell(dx**2)*bell(dy)*.28*p
 elif n<=2449:
  p=key([(2440,.0),(2441,.21),(2443,.47),(2444,1.),(2445,.78),(2446,.4),(2447,.19),(2448,.0)],n)[0]
  w=p*bell((X-cx)/143)*bell((Y-h-56)/96.)
  b=remap(a,0.,-.60*14*w)
  b[:,:,3]*=(1.-.19*w)
  dx=(X-cx+3)/93;dy=(Y-h+25+11*dx)/49
  fog=.61*p*bell(dx**2)*bell(dy)
  front=bell((X-cx-8)/80)*bell((Y-h-3)/27.)
  back=bell(((X-cx-33)/125)**2)*bell((Y-h-67)/26.)
  b[:,:,3]*=1.-.48*p*front
  fog=fog*(1.-p*.76*front)+.44*p*back
 else:
  p=key([(2455,.0),(2459,.75),(2462,1.),(2463,1.),(2464,.88),(2465,.62),(2467,.28),(2468,.0)],n)[0]
  dx=(X-cx+14)/95;dy=(Y-h+75)/85
  ring=np.sqrt(dx**2+dy**2)
  # Refraction on the left rim of the pressure front.
  highlight=.57*p*bell((ring-1.06)/.07)*bell((dy+.03)/.71)*ease(-dx)
  fog=p*.69*bell((dx+.17)/1.1)*bell(dy/1.12)
  def dab(rgb,w):
   al=b[:,:,3]/255.
   a2=w+al*(1.-w)
   b[:,:,:3]=mix(b[:,:,:3],np.array(rgb,'f'),w/np.maximum(a2,.00005))
   b[:,:,3]=a2*255.
  dab([177,185,172],highlight)
 al=np.clip(b[:,:,3]/255.,0.,1.)
 a2=fog+al*(1.-fog)
 b[:,:,:3]=mix(b[:,:,:3],np.array([115,91,61],'f'),fog/np.maximum(a2,.00005))
 b[:,:,3]=a2*255.
 return u8(b)
def build(ns):
 data=copy.deepcopy(MAN);items=[]
 for o in data['layers']:
  n=int(o['keys'][0][0])
  if n not in ns or o['pass'] not in ['water','damp']:continue
  t=o['name'].split('_')[0]
  if t not in ['R','L','Thaw']:continue
  other='L' if 2440<=n<=2449 else 'R'
  b,x,y=part(n,t);changed=False
  if t=='R' and (2419<=n<=2423 or 2438<=n<=2471):
   b=lace(b,x,n);changed=True
  if (t==other) and n in tips:
   b=sole(b,t,n);changed=True
  if t=='Thaw' and (2419<=n<=2424 or 2441<=n<=2447 or 2456<=n<=2467):
   b=wash(b,x,y,n,part(n,other));changed=True
  if not changed:continue
  path=HOME/o['pass']/(o['name']+'.png')
  save(path,b)
  o['file']=path.relative_to(TOP).as_posix()
  items.append(o)
 for key,out in [('layers',data),('replacements',dict(layers=items))]:
  (HOME/(key+'.json')).write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
 print('Changed',len(items),'of',len(data['layers']),flush=True)
if __name__=='__main__':
 ns=list(range(2419,2472))
 build(ns)
