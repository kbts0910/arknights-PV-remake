"""A six-letter title. Disagreeing shutter directions resolve into one inscription."""
from .cascade import *
def merge(a,opacity):
 return unit(a*(1-opacity)+opacity)
def zoom(sample):
 if sample==1681:return [(0,360),(784,898),(1380,1487),(1798,1870)]
 if sample==1682:return [(0,361),(465,622),(810,1143),(1222,1478),(1490,1868)]
 if sample==1683:return [(41,641),(805,1859)]
 if sample<=1685:return [(133,614),(946,1664)]
 if sample==1686:return [(139,458),(1064,1464)]
 return [(97,469),(1036,1362)]
def split(s,n):
 # Only the two-valued ink is sampled at the extreme shutter. No scene colour.
 for j,(x,r) in enumerate(zoom(n)):
  top=432
  bg,ref=field(n,(x,top,r-x,214))
  k=charcoal(bg,ref,17)
  g=value(ref);v=value(bg)
  y,u=np.indices(g.shape)
  k=np.maximum(k,unit((v-g-6)/np.maximum(7,v-25))*unit((33.-g)*.1))
  near=unit((46.-g)*.04)*unit((v-14)*.05)
  darkzone=unit((49-v)/22.)
  k=np.maximum(k,near*darkzone)
  k=unit((k-.066)*1.10)
  k[:10]=0;k[206:]=0
  if n==1681 and x==784:
   # Only Y occupies the coat. Coloured slash below it is not ink.
   k*=unit((u-8)*.18)
   k[113:,86:]=0
   k[88:,:34]=0
  if 1682<=n<=1686 and x>756 and n!=1682:
   mid={1683:(958,1715),1684:(1022,1457),1685:(1022,1457),1686:(1217,1346)}
   l,r=mid[n]
   k[(u+x>=l)&(u+x<r)&(y>27)&(y<=192)]=1.
  if n==1683:
   k[(x+u>=889)&(x+u<=966)&(y>=45)&(y<=177)]*=unit((34.-g[(x+u>=889)&(x+u<=966)&(y>=45)&(y<=177)])*.1)
  if x>914 or (n==1681 and x>1320):
   # The miniature colophon is a separate layer. Clear its surrounding letterspace.
   if n>=1687:
    right=[1306,1309,1316,1320,1324,1326][n-1687]
    k[(x+u>right-29)&(y>63)&(y<153)]=0.
   elif n==1681 or n==1682 and x==1222:
    k*=unit((36.-g)*.10)
  cnt,labels,stat,_=c.connectedComponentsWithStats((k>.26).astype('uint8'),8)
  keep=(stat[:,4]>55).astype('uint8');keep[0]=0
  k*=c.dilate(keep[labels],np.ones((7,7),'uint8'))
  if n in (1681,1682) and x>=784 and x<1222:
   k*=unit((36.-g)*.085)
  if n>1686 and x>914:
   k=c.morphologyEx(k,c.MORPH_CLOSE,np.ones((2,2),'uint8'),anchor=(0,1))
  col=[(25,21,20),(22,18,16)][int(x>700)]
  name=f'P_Sky_Shutter_{n}_{j}'
  s.still(name,tone(k,col),87,n,n,x=x,y=top)
def sky(s):
 for n in range(1681,1693):split(s,n)
 for k,divide,x0,slope in [('The',[0,98,190,373],96,[13,0,-15]),('Word',[0,107,210,328],1048,[12,9,-12])]:
  a=read(ROOT/f'S05/standard/type/Sky{k}.png')[:,:,3].astype(np.float32)/255.
  # Vary the focal plane inside the letters while the scene behind them goes out of focus.
  for i,name in enumerate('THE' if k=='The' else 'SKY'):
   start=divide[i];end=divide[i+1];pad=16
   m=c.copyMakeBorder(a[:,start:end],pad,pad,pad,pad,c.BORDER_CONSTANT)
   if name=='H':
    m[:pad+27,:pad+9]=c.dilate(m[:pad+27,:pad+9],np.ones((1,7),'uint8'))
   if name=='T':m[:pad+33]=c.dilate(m[:pad+33],np.ones((1,3),'uint8'))
   Y,X=np.indices(m.shape,dtype='float32');X=X+start-pad;Y-=pad
   blur=c.GaussianBlur(m,(0,0),4.2)
   keys=[];peaks=[]
   for n in range(1693,1716):
    y=np.interp(n,[1693,1700,1711,1712,1713,1715],[436.6,436.5,436.4,433.2,423.8,424.2])
    x=x0+slope[i]*np.interp(n,[1693,1696,1700,1705,1711,1715],[1.,.60,.31,.106,.024,0.])
    keys.append([n,x+start-pad,y-pad,1.,1.,0.])
   # Four stepped matte exposures per letter, keeping the appropriate contour sharp.
   for j,(p,q,v) in enumerate(((1693,1696,1.),(1697,1701,.74),(1702,1706,.46),(1707,1710,.145),(1711,1715,0.))):
    if k=='Word':zone=np.maximum(unit((X-48-Y*.27)/44)*unit((121-X-Y*.03)/21),unit((Y-68)/49)*unit((X-150)/24)*unit((293-X)/45))
    else:zone=unit((X-20)/134)*unit((216-X)/56)*unit((Y-43)/108)
    out=unit(m*(1-zone*v)+blur*zone*v*1.22)
    rgb=(26,22,21) if k=='The' else (20,17,15)
    s.track(f'P_Sky_{name}_{p}',tone(out,rgb),87,[r for r in keys if p<=r[0]<=q])
def build():
 s=Stack(D,1477,1715,0,(1920,1080))
 sky(s)
 raw=json.loads((D/'rising.json').read_text())
 s.layers.extend(raw['layers'])
 s.dump('symbols.json')
if __name__=='__main__':build()
