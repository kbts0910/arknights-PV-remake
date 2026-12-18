"""Kinetic lettering. The source lettering is separated into tintable single-word stencils.
Re-use the same stencils for the enlarged and carbon-paper impressions."""
from .letters import *
from Studio.layers import over
trackpoints=dict(np.load(R/'letters.npz'))
def position(k,n):
 n0,x,y,r,t,lo,hi=letters[k]
 if k.startswith('Side'):return x,y
 v=y-(step(n)-step(n0))*(1.805 if n0<997 else 2.506)
 u=x
 p=trackpoints[k]
 if lo<=n<=hi:
  _,a,b,q,e=p[n-lo]
  if k in ('Spirits','Broken','Shadows','Undone','Cast','While') and q>.16:u=a
  if k=='Strength' and q>.18:v=b
 if k=='Spirits' and n<867:u=260+(867-n)*4
 if k=='Broken' and n<895:u=486+(895-n)*10
 if k=='Echo' and n>=1048:v-=441
 if k=='TopEye':
  u=envelope([(1054,1381),(1062,1380),(1078,1372),(1083,1372),(1099,1376),(1112,1371)],n)
  v+=envelope([(1054,-20),(1064,-16),(1071,-8),(1083,0),(1094,-3),(1106,-11)],n)
 if k=='LowEye':
  u=envelope([(1060,1050),(1069,1078),(1078,1098),(1085,1113),(1092,1109),(1101,1093)],n)
  v+=envelope([(1060,-9),(1071,-3),(1083,0),(1101,-9)],n)
 return float(u),float(v)
def clipped(k,ns,pad=18):
 n0,x,y,r,t,*_=letters[k]
 w=r-x+2*pad;h=t-y+2*pad
 q=[]
 for n in ns:
  a,b=position(k,n)
  dx=a-pad;dy=b-pad
  if k=='Echo':h+=0
  # BGR to neutral density. The red strand changes position behind the neutral lettering.
  raw=c.getRectSubPix(scan()[n-740],(w,h),(float(dx+(w-1)*.5),float(dy+(h-1)*.5)))
  q.append(raw.astype(np.float32))
 return np.stack(q)
def glyph(k,times,pad=18):
 crop=clipped(k,times,pad)
 w,h=crop.shape[2],crop.shape[1]
 Y,X=np.indices((h,w),dtype=np.float32)
 dx=np.maximum(pad-X,X-w+pad);dy=np.maximum(pad-Y,Y-h+pad)
 rect=ease(np.maximum(dx,dy),12,1)
 center=ease(np.maximum(dx,dy),4,0)
 if k=='Echo':
  im=crop.min(3)
  grey=np.percentile(im,50,axis=0).astype(np.float32)
  ink=unit((grey-30)/180.)*rect
  floor=c.erode(grey,np.ones((33,33),np.uint8))
  ink*=unit((grey-floor-10)/68.)
  ink*=ease(Y,h-8,h-26)*ease(X,4,21)*ease(X,w-8,w-27)
  return ink.astype(np.float32)
 im=crop[:,:,:,2]
 q=85 if len(times)>3 else 50
 grey=np.percentile(im,q,axis=0).astype(np.float32)
 local=c.GaussianBlur(c.dilate(grey,np.ones((15,13),np.uint8)),(0,0),3)
 local=np.maximum(116.,local)
 ink=unit((local-grey-4)/np.maximum(95.,local-10.))
 if k=='Shadows':
  ink=unit(ink*1.18)*unit((193-grey)/51)
 if k in ('The','Fight','Rages','On','While','Cast','Undone'):
  ink*=ease(grey,202,97)
  if k in ('The','Fight','While'):ink=unit(ink*1.15)
 if k=='Strength':ink=unit(ink*1.08)
 if k in ('Side1','Side2','Start','Verse'):ink*=center
 # Inverted subtractive lettering. Avoid adhering the local paper or the strand to a letter.
 ink=unit(ink*(.84*rect+.16*center)*1.086)
 blur=c.GaussianBlur(ink,(0,0),1.02)
 ink=unit(ink+.48*(ink-blur))
 ink=np.where(ink>.036,ink,0.).astype(np.float32)
 return ink
def stamp(ink,level=0,white=False,orange=False,soft=False,seed=111):
 rng=np.random.default_rng(seed)
 z=ink.astype('float32')
 h,w=z.shape
 color=230 if white else 3
 pig=np.full((h,w,3),color,np.uint8)
 if orange:pig[:]=(16,102,215)
 halo=c.GaussianBlur(c.dilate(z,np.ones((5,5),np.uint8)),(0,0),5.)
 if soft:
  z=c.GaussianBlur(z,(0,0),1.8)
  z=unit(z+.7*halo)
  z=unit(z*(.56+.52*rng.random((h,w),dtype='float32')))
 return np.dstack((pig,u8(unit(z)*255)))
def ghost(ink,heavy=False):
 z=ink.astype(np.float32)
 halo=c.GaussianBlur(c.dilate(z,np.ones((7,7),np.uint8)),(0,0),4.4)
 ratio=1.75 if heavy else 1.27
 mono=np.full(z.shape,241,np.uint8)
 return np.dstack((mono,mono,mono,u8(255*unit(halo*ratio))))
def eye():
 # Vector engraving with a thin orbit and a vertically shaded pupil.
 size=152;f=4
 y,x=np.indices((size*f,size*f),dtype=np.float32)
 x=x/f-76;y=y/f-76
 r=np.hypot(x,y)
 inside=unit(1.-r/64)
 ring=np.exp(-((r-52.7)/.86)**2)
 lim=11.4*(1.-(y/31.8)**2)
 lens=unit(lim-abs(x)+.5)
 edge=unit(1.-abs(lim-abs(x))*.64)*unit(lim+.82)
 alpha=unit(ring+.8*edge+(.54-y*.009)*lens+.20*np.exp(-((r-52)/8.)**2))
 z=c.resize(alpha,(size,size),interpolation=c.INTER_AREA)
 return z
def typeset():
 s=Stack(D,740,1113)
 recipes={
 'Start':(843,988,range(879,908,2),[(843,.06),(849,.50),(858,.81),(870,1)]),
 'Verse':(843,996,range(899,925,2),[(843,.06),(849,.50),(858,.81),(870,1)]),
 'Spirits':(865,996,range(891,965,4),[(865,.045),(870,.34),(877,.63),(886,.87),(894,1)]),
 'Broken':(894,996,range(918,957,2),[(894,.085),(898,.32),(906,.62),(913,.87),(929,1)]),
 'Signs':(896,996,range(911,953,2),[(896,.05),(906,.51),(917,.84),(937,1)]),
 'Strength':(929,996,range(955,984,2),[(929,.06),(937,.5),(946,.82),(958,1)]),
 'Undone':(952,996,range(965,987),[(952,.3),(959,.59),(966,1)]),
 'Shadows':(997,1047,range(1000,1018,1),[(997,.58),(1004,.80),(1016,1)]),
 'Cast':(1017,1047,range(1027,1048),[(1017,.65),(1023,.75),(1033,1)]),
 'While':(1017,1047,range(1019,1048),[(1017,.59),(1023,.75),(1033,1)]),
 'Echo':(1016,1089,range(1025,1046),[(1016,.18),(1017,.47),(1018,.90),(1026,1),(1067,.8),(1089,.55)]),
 'The':(1048,1113,range(1051,1061),None),
 'Fight':(1053,1113,range(1056,1063),None),
 'Rages':(1062,1113,range(1067,1090),None),
 'On':(1078,1113,range(1081,1099),None),
 'TopEye':(1054,1113,None,[(1054,.48),(1057,1)]),
 'LowEye':(1061,1113,None,[(1061,.51),(1064,1)]),
 'Side1':(842,1113,range(849,865),[(842,.0),(849,1)]),
 'Side2':(968,1113,range(989,1012),[(968,.02),(975,.71),(984,1)])}
 for ix,(k,(f,l,times,fade)) in enumerate(recipes.items()):
  pad=18 if times else 22
  z=glyph(k,times,pad) if times else eye()
  if k=='Undone':
   # Dry horizontal ink trails, disappearing toward the previous word.
   z=np.pad(z,((0,0),(182,0)))
   rng=np.random.default_rng(178)
   for j in range(500):
    x=int(rng.integers(0,210));y=int(rng.choice([18,86])+rng.normal()*1.72)
    c.line(z,(x,y),(x+int(rng.integers(1,17)),y),float(rng.uniform(.08,.52)),1)
   z[:,:182]*=np.clip(np.linspace(0,1.2,182),0,1)[None,:]
  if k.startswith('Side'):
   z=np.pad(z,((0,0),(0,101)))
   z[pad+14,pad+letters[k][3]-letters[k][1]+14:]=.78
  def path(lo,hi,alpha=1.,scale=1.,dx=0,dy=0):
   keys=[]
   for n in range(lo,hi+1):
    x,y=position(k,n);a=envelope(fade,n) if fade else 1.
    keys.append([n,x-pad*scale+dx-(182 if k=='Undone' else 0),y-pad*scale+dy,scale,a*alpha,0])
   return keys
  name='V_T_'+k
  if k in ('Shadows','Cast'):
   shade=stamp(z,white=(k=='Shadows'),soft=True)
   s.track(name+'_offset',shade,10,path(1018,1047,.90 if k=='Shadows' else .14,2.57,-167,-270 if k=='Shadows' else -50))
  if k!='Echo':
   g=ghost(z,k in ('Undone','While','The','Fight','Broken','Shadows','Cast','Rages','On'))
   if k in ('TopEye','LowEye'):
    y,x=np.indices(z.shape,dtype='float32')
    g[:,:,3]=u8(255*unit(g[:,:,3]/196.+.65*ease(np.hypot(y-76,x-76),56,38)))
   s.track(name+'_paper',g,11+ix*.015,path(f,l,.87 if not times else .96))
  if k=='Echo':
   g=np.zeros((378,114),dtype='float32')
   c.fillPoly(g,[np.int32([(6,0),(95,0),(64,93),(60,154),(79,291),(59,371),(42,323),(50,154),(40,119)])],.42)
   c.polylines(g,[np.int32([(6,0),(54,132),(41,318),(59,371),(79,290),(55,132),(95,0)])],False,.95,4,c.LINE_AA)
   sp=stamp(c.GaussianBlur(g,(0,0),1.5),white=True,soft=True)
   s.track(name+'_swash',sp,10.7,path(1016,1047,.84,1,21,-290))
  if k in ('The','Fight','Rages','On'):
   hold=2 if k!='The' else 3
   s.track(name+'_ember',stamp(z,orange=True),11.009+ix*.015,path(f,f+hold-1))
   f+=hold
  s.track(name,stamp(z,white=(k=='Echo')),11.009+ix*.015,path(f,l))
  print(name,z.shape,flush=True)
 # The large alternating impressions live in their own group.
 s.layers=[o for o in s.layers if 'Echo' not in o['name'] and '_offset' not in o['name']]
 s.dump('lyrics.json')
if __name__=='__main__':typeset()
