"""Silhouette of the battlements, masks and illumination tools."""
from .traveller import *
from scipy.ndimage import distance_transform_edt as edt
# At F4855. Roof ornaments, railings and lamp housings are separate.
CITADEL=[(-48,369),(20,369),(20,361),(35,361),(35,339),(150,339),(160,363),(230,365),(240,361),(242,371),
 (250,386),(249,433),(255,433),(257,403),(278,405),(269,470),(276,470),(280,433),(367,433),(380,451),
 (380,464),(480,464),(485,450),(496,450),(496,434),(501,430),(580,430),(595,453),(596,462),(683,462),
 (685,482),(707,482),(707,468),(800,467),(800,460),(826,460),(826,443),(970,443),(984,465),(1118,466),
 (1118,476),(1146,476),(1146,465),(1320,464),(1320,443),(1331,423),(1420,421),(1420,441),(1428,448),
 (1428,464),(1444,464),(1447,446),(1520,446),(1522,423),(1531,405),(1550,411),(1565,411),(1572,405),
 (1595,404),(1600,396),(1620,399),(1630,392),(1640,371),(1650,371),(1652,351),(1666,323),(1779,322),(1784,347),
 (1918,349),(1920,338),(1968,338)]
LEFT,BASE=-40,300
ww,hh=2000,640
def poly(path,w=ww,h=hh,dx=LEFT,dy=BASE):
 p=np.zeros((h,w),'uint8')
 c.fillPoly(p,[np.rint((np.array(path)-np.array([dx,dy]))*8.).astype('int32')],255,lineType=c.LINE_AA,shift=3)
 return p
@lru_cache(1)
def horizon():
 p=poly(CITADEL+[(1968,961),(-48,961)])
 for x,y,x1,y1 in [(380,464,482,463),(591,462,681,462),(800,460,828,460),(1443,446,1521,446)]:
  for j in range(x,x1,9):
   c.line(p,(j-LEFT,y-BASE),(j-LEFT,y-4-BASE),255,1,c.LINE_AA)
  c.line(p,(x-LEFT,y-BASE-5),(x1-LEFT,y1-BASE-5),255,1,c.LINE_AA)
 return c.GaussianBlur(p,(5,5),.71)
def wallsky(n):return expose(horizon(),n,start=(LEFT,BASE))
def stone(q,n):
 return local(q,n,ww,hh,start=(LEFT,BASE))
def rectmask(n):
 q=frame(n);b,g,r=c.split(q)
 m=(g>150)&(b>125)
 edge=m.astype('uint8')
 if n<4858:
  for a,x in [(4811,43),(4815,448),(4819,1090),(4827,1463)]:
   if a<=n<=a+1:
    roi=np.s_[257:516,x:x+408]
    edge[roi]|=(r[roi]>85)&(r[roi].astype('float32')-g[roi]>48.)
  edge[520:]=0
 else:
  if n<4861 or n>=4884:
   # Warm orange received light remains in the floor. Only locally
   # red strokes with a strong gradient are excluded from the sample.
   diff=c.subtract(r,g)
   edge|=(diff>56)&(c.subtract(diff,c.GaussianBlur(diff,(0,0),9.))>13)
  edge[:,:347]=0;edge[:,1564:]=0
 return edge
def expand(mask,r=4):
 return c.dilate(mask.astype('uint8'),np.ones((2*r+1,2*r+1),'uint8')).astype(bool)
def clear(n,strict=False):
 j=expand(rectmask(n),16 if strict else 10)
 j|=expand(body(n)>28,9 if strict else 4)
 j[:2]=1;j[int(min(813,curtain(n)-2)):]=1
 return ~j
def spread(a,w=None):
 # Multiscale masked extension. No texture from a foreground cel is sampled
 # to complete its background, even at lower octaves.
 if w is None:w=np.isfinite(a).all(-1)
 w=w.astype('float32')
 a=np.nan_to_num(a.astype('float32'))*w[...,None]
 pyramid=[]
 while min(w.shape)>3:
  pyramid.append((a,w))
  a=c.pyrDown(a);w=c.pyrDown(w)
 result=a/np.maximum(w[...,None],1.e-8)
 for m,k in reversed(pyramid):
  up=c.pyrUp(result,dstsize=(k.shape[1],k.shape[0]))
  result=(m+up*(1.-k[...,None]))
 return result
def grid(q,w,dim=(96,41),sigma=.67):
 a=c.resize(q*w[...,None].astype('float32'),dim,interpolation=c.INTER_AREA)
 b=c.resize(w.astype('float32'),dim,interpolation=c.INTER_AREA)
 if sigma>=.01:a=c.GaussianBlur(a,(0,0),sigma);b=c.GaussianBlur(b,(0,0),sigma)
 return spread(a/np.maximum(b[...,None],1.e-8),unit(b/.36))
def transform(M,x,y):
 p=M@np.array([x,y,1.])
 return [float(p[0]),float(p[1]),math.hypot(*M[0,:2]),math.degrees(math.atan2(M[0,1],M[0,0]))]
def crop(r,m,border=3):
 l,t,w,h=c.boundingRect(m)
 l=max(l-border,0);t=max(t-border,0)
 r=r[t:t+h+2*border,l:l+w+2*border]
 return r,l,t
def walls():
 q=np.hstack([frame(4855)])
 patches=[]
 for n in [4811,4828,4840,4855,4858,4862,4870,4876,4878,4881]:
  f=frame(n);g=u8(f.astype('float32')*1.95)
  w=wallsky(n)
  w[~clear(n)]=0
  g[c.morphologyEx(w,c.MORPH_GRADIENT,np.ones((3,3),'uint8'))>17]=[10,220,125]
  v=int(wall(n)[1,2])
  g=g[310+v:558+v]
  c.putText(g,str(n),(16,194),0,1.3,(122,200,230),2,c.LINE_AA)
  patches.append(fit(g,.72))
 save(S/'cornice.jpg',np.vstack(patches))
if __name__=='__main__':walls()
