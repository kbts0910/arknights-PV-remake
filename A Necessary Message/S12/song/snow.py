"""Clean the translucent sparks attached to the common shoulder underpaint.
The folded scarlet piping and paper edge are repainted as independent paths.
A second piece of graded vellum shades the gold ripple of the upper sleeve.
Nothing here animates with the air currents except the actual falling flecks.
"""
from dust import *
from validate import *
WEATHER=[
 ('Dust',(1697.,772.),(22.,12.),3.2,[196.,216.,242.],.88),
 ('Rim',(1705.,766.),(21.4,9.6),1.04,[246.,247.,254.],.99),
 ('Lower',(1760.,871.),(11.3,7.8),2.15,[246.,248.,253.],.99),
 ('Tail',(1776.,853.),(21.2,15.5),3.08,[246.,248.,253.],1.),
 ('Grain',(1756.7,903.6),(6.5,4.55),.94,[246.,248.,253.],1.),
 ('Chip',(1789.6,1021.7),(6.1,5.),.66,[245.,247.,253.],.95),
 ('Bleed',(1786.,1044.),(14.,8.),1.03,[243.,246.,251.],.93),
 ('Pool',(1810.,1046.),(26.1,13.2),1.35,[244.,246.,253.],.99),
 ('Last',(1830.,1044.),(13.8,9.3),1.25,[248.,248.,252.],.98)]
RANGE=[('B',4376,4416,.29),('C',4417,4417,11.8),('C',4418,4420,4.),('C',4421,4513,.55),('C',4514,4518,1.76),('C',4519,4520,5.2)]
def shoulder():
 rect=(1632,734,1838,948);x,y=rectmap(rect)
 def S(*paths,f=1.,w=0):return shape(*paths,where=rect[:2],size=wh(rect),feather=f,stroke=w)
 master=material()[box(rect)]
 # Colder slate under the drifting white flakes.
 under=U([65.,56.,48.])+np.maximum(0.,y-890.)[:,:,None]*.10
 under+=np.maximum(0.,860.-y)[:,:,None]*.044
 under+=.22*U(master-blur(master,2.11).astype(U))*fade(U(gray(master)),94.,66.)[:,:,None]
 def stroke(color,*curves,f=.64,w=0):
  nonlocal under
  alpha=S(*curves,f=f,w=w)[:,:,None]
  under+=(U(color)-under)*alpha
 stroke([246.,248.,251.],'M1730 778 L1778 869 1802 910 1840 908 1840 770Z',f=1.12)
 stroke([70.,77.,103.],'M1750 874 L1797 890 1818 931 1791 933 1756 892Z')
 stroke([78.,94.,144.],'M1756 891 Q1774 904 1818 917 L1816 948 1790 949Z',f=2.)
 stroke([62.,63.,93.],'M1700 865 Q1733 873 1757 875 L1793 891 1755 884 1692 884Z')
 stroke([54.,48.,49.],'M1716 881 Q1758 875 1784 890 Q1743 882 1716 885Z')
 stroke([72.,68.,109.],'M1691 890 Q1732 881 1760 884 L1795 892',w=1)
 stroke([73.,91.,169.],'M1747 881 Q1768 880 1796 893',w=2)
 stroke([69.,96.,198.],'M1769 884 L1795 892',w=1,f=.42)
 alpha=S('M1744 840 Q1755 827 1771 839 L1795 878 1788 891 1762 898 1763 914 Q1736 938 1728 919 L1731 870Z',f=2.27)
 # The raised sleeve. A white transparent facet running next to it belongs
 # to the drifting gold flake, not to the rigid sleeve itself.
 top=S('M1658 766 L1695 752 1711 761 1725 783 1703 798 1660 801Z',f=3.25)
 ground=U([69.,61.,54.])-.016*(x-1700.)[:,:,None]
 under+=(ground-under)*top[:,:,None]
 alpha=np.maximum(alpha,top)
 return rect,paint(under,alpha)
def apply(p):
 rect,ink=shoulder()
 for q,first,last,sigma in RANGE:
  name=q+'.Cloth.Fold.'+str(first)
  z=soften(ink,sigma,1) if sigma>.6 else ink
  steps=[affinekey(n,chain(local(q,n),move(*rect[:2])),phase(q,n)*np.interp(n,[4416,4417,4418,4421,4514,4520],[1.,.26,.79,1.,1.,.41])) for n in range(first,last+1)]
  p.place(name,save(name,z),11.42,steps,role='underpaint',shot=q)
def snow(p):
 orig=json.loads((D/'air.json').read_text(encoding='utf8'))['layers']
 p.layers.extend(it for it in orig if it['piece'] not in {a[0] for a in WEATHER} and not (it['shot']=='C' and it['piece']=='Tilt'))
 for j,(tag,(px,py),radii,sigma,col,opacity) in enumerate(WEATHER):
  w,h=124,112
  x,y=rectmap((0,0,w,h));x-=w*.5;y-=h*.5
  a,b=radii
  dx=.844*x-.535*y
  dy=.535*x+.844*y
  radius=np.sqrt((dx/a)**2+(dy/b)**2)
  alpha=fade(radius,1.14,.89)
  if tag=='Chip':alpha=clip(1.81-abs(x)/6.-abs(y)/12.)
  alpha=blur(alpha,sigma)*opacity
  for q,first,last,lens in RANGE:
   keys=[]
   for n in range(first,last+1):
    u,v=gust(n)
    val=phase(q,n)
    if n>4496:val*=1.-.06*fade(float(n),4497.,4520.)
    keys.append(affinekey(n,chain(local(q,n),move(px+u-w*.5,py+v-h*.5)),val))
   name=q+'.Snow.'+tag+'.'+str(first)
   ref=save(name,paint(col,blur(alpha,lens)))
   p.place(name,ref,11.536+j*.002,keys,role='ember',piece=tag,shot=q)
def build():
 p=Plan();apply(p);snow(p);p.finish('snow')
def test():
 s=scene(['march','snow','wide','wind','middle','first','sun','peace','strife_bridge','chorus_1','chorus_2','chorus_3','chorus_4','chorus_5','spine','disperse'])
 rect=(1630,741,1820,946)
 rows=[];means=[]
 ids=[4394,4417,4427,4438,4450,4467,4492,4502,4516]
 for n,v in grab(ids):
  q=s.render(n)
  p=load('exposed'+str(n)+'.png')
  m=chain(local('C' if n>4416 else 'B',n),move(*rect[:2]))
  f=lambda view:warp(view,m,wh(rect),True,cv.INTER_CUBIC)
  a,b,c=map(f,[v,p,q])
  tile=np.hstack([a,b,c])
  cv.putText(tile,str(n),(4,185),0,.52,(22,129,215),1,cv.LINE_AA)
  before=cv.absdiff(a,b).mean()
  after=cv.absdiff(a,c).mean()
  print(n,'MAE',np.round([before,after],2),flush=True)
  rows.append(tile);means.append([before,after])
  if len(rows)==3:dump('ribbon'+str(n),np.vstack(rows));rows=[]
 print('mean',np.mean(means,0))
if __name__=='__main__':
 build()
 if 'test' in sys.argv:test()
