"""Paint the plastic, printed layers and radial optical ramps in object coordinates."""
from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np,cv2,os,json
os.chdir(Path(__file__).resolve().parents[1])
A=Path('assets')
def save(name,a):
 Image.fromarray(np.clip(a,0,255).astype('uint8')).save(A/(name+'.png'))
W,H=2500,1850
def panel(frost):
 im=Image.new('RGB',(W,H),'#f2eeeb' if frost else '#e6dfd7')
 d=ImageDraw.Draw(im)
 lines=[[(16,1845),(16,26),(2484,26),(2484,1835),(16,1845)],[(18,473),(80,473),(122,426),(122,242),(174,185),(1214,185),(1240,202),(2297,202),(2362,253),(2362,471),(2394,505),(2394,1507),(2210,1710),(232,1710),(208,1685),(208,246)],[(69,306),(69,184),(145,130),(921,130),(967,158),(1232,158),(1250,183),(1838,183),(1881,154),(2174,154),(2220,121),(2430,121)],[(1237,192),(1182,120),(1210,111),(1260,147),(1340,147),(1364,183)],[(1650,180),(1677,151),(1793,151),(1840,114),(1860,140),(1820,181)],[(225,1734),(2218,1734),(2417,1517)]]
 for l in lines:
  d.line([(x+5,y+5) for x,y in l],fill='#f5f0ee' if frost else '#fffbf6',width=6)
  d.line(l,fill='#ece6e4' if frost else '#b6a59b',width=4)
 d.rectangle((0,0,2499,10),fill='#f1ebe6' if frost else '#b29f90')
 d.line((38,17,2420,17),fill='#eae5df' if frost else '#fff9ef',width=4)
 d.rectangle((8,24,20,1828),fill='#f6f1ef')
 if not frost:
  d.line([(594,186),(594,1492),(1524,1492),(1524,1276),(2122,1276),(2122,327),(1440,327),(1440,208)],'#c7bcb5',3)
  for r in [12,27,62,74]:
   d.ellipse((2134-r,1542-r,2134+r,1542+r),outline='#b9aca6',width=4)
  # Edges of the transparent film extending beyond the two machined rims.
  for box,a0,a1 in [((1515,282,2097,911),178,335),((1547,311,2118,914),184,354),
                    ((665,538,1664,1330),318,424),((788,442,1540,1205),320,394)]:
   d.arc(box,a0,a1,fill='#b7aba3',width=3)
   d.arc(tuple(v+4 for v in box),a0,a1,fill='#f1eae3',width=2)
  for j in range(3):
   box=(630+j*66,493-j*22,1630+j*34,1386-j*30)
   d.arc(box,321,425,fill='#c8bab2',width=3)
   d.arc(box,335,415,fill='#d6cbc4',width=16)
   d.arc(box,331,412,fill='#ece4db',width=2)
  for x,y in [(443,725),(381,1080),(530,1138)]:
   d.polygon([(x-60,y-10),(x-21,y-42),(x+46,y-18),(x+10,y+13),(x+19,y+41)],fill='#817977')
   d.polygon([(x-19,y-20),(x+44,y-18),(x+11,y+10)],fill='#706768')
   d.line([(x-52,y-12),(x-14,y-19),(x+15,y+34)],fill='#bbb5af',width=4)
   d.line([(x-40,y-23),(x+10,y+25)],fill='#afa7a4',width=3)
  for l in [[(997,442),(1750,299)],[(1184,1352),(1934,906)],[(1278,1293),(1560,1105),(1657,954),(1663,800),(1601,652)]]:
   d.line(l,'#bcb1ae',3)
 for j in range(10):
  x=1665+42*j;y=1642
  d.line((x,y,x+50,y-94,x+84,y-94),'#d7cdc6' if frost else '#a89c91',9 if frost else 5)
  d.line((x+7,y,x+57,y-94),'#faf7f2' if frost else '#fff8ef',6)
  d.rectangle((x-6,y+9,x+1,y+17),fill='#d2c7c0')
 for x in (456,535):d.rectangle((x,1530,x+11,1553),fill='#e4ded9' if frost else '#93887e')
 # A grazing strip light and two faint internal reflections across the clear PET.
 y,x=np.ogrid[:H,:W]
 relief=2.7*np.exp(-((x-310-y*.19)/445)**2)-1.9*y/H
 relief=relief+4*np.exp(-((y-1610+.11*x)/100)**2)-5*np.exp(-((x-70)/13)**2)
 if frost:relief*=.48
 return np.uint8(np.clip(np.array(im)+relief[...,None],0,255))
base=panel(False);frost=panel(True)
rng=np.random.default_rng(24)
def ring(small):
 n=1200;y,x=np.ogrid[-1:1:n*1j,-1:1:n*1j]
 r=np.hypot(x,y);ang=np.arctan2(y,x)
 pal=[(.0,'e2dcd6'),(.51,'e2dcd6'),(.519,'f1e9e1'),(.53,'7b7070'),(.55,'918782'),(.57,'655b60'),(.59,'c2b7ad'),(.604,'eee7de'),(.618,'746866'),(.647,'968884'),(.65,'ece3dd'),(.69,'d8cdbe'),(.71,'b6aba6'),(.725,'eae2db'),(.76,'b7aea8'),(.83,'d0c6bf'),(.89,'c3b9b4'),(.92,'b2a8a3'),(.95,'948d8c'),(.969,'766e70'),(.978,'aba3a0'),(.99,'797374'),(1,'dfd7d2')]
 if small:pal=[(0,'e2dcd6'),(.29,'e2dcd6'),(.312,'8e7f77'),(.321,'eee9e3'),(.385,'f8f4ed'),(.398,'b67940'),(.52,'ad6b36'),(.538,'ede5dd'),(.551,'88695e'),(.587,'806965'),(.61,'ab9082'),(.625,'866967'),(.7,'735c5b'),(.79,'8a7774'),(.816,'b4a9a3'),(.835,'6d625f'),(.849,'ccc2bb'),(.925,'e1dad3'),(.946,'b6aaa3'),(.955,'eee9e0'),(.99,'d7cfc8'),(1,'a79c96')]
 a=np.stack([np.interp(r,[p[0] for p in pal],[bytes.fromhex(p[1])[k] for p in pal]) for k in range(3)],2)
 if not small:
  a[(r>.565)&(r<.604)&(abs(ang)>1.97)]=[166,97,43]
  a[(r>.93)&(r<.987)&(ang>-.08)&(ang<2.25)]=[169,100,53]
  for theta in [-2.57,-1.86,-1.65,.91,1.94,3.05]:
   a[(abs(ang-theta)<.006)&(r>.64)]-=29
   a[(abs(ang-theta-.011)<.006)&(r>.64)]+=18
 noise=cv2.resize(rng.normal(0,1,(24,24)),(n,n),interpolation=cv2.INTER_CUBIC)
 a+=(noise*5+7*np.cos(ang*5)+9*np.sin(ang*2)+6*np.cos(ang*11)*(r>.79))[:,:,None]
 # Offset the internal bushing and the clear protective cover. Angled
 # catches on the rim are geometric arcs; brushed highlights follow radius.
 if small:
  a[r<.402]=[229,218,211]
  a[(r>.299)&(r<.317)]=[147,133,121]
  a[(r>.325)&(r<.346)]=[232,224,215]
  a[(r>.402)&(r<.521)]=[172,103,51]
  a[(r>.526)&(r<.534)]=[239,226,216]
  a+=np.exp(-((r-.705)/.12)**2)[...,None]*np.array([12,7,1])
  a+=np.exp(-((r-.905)/.05)**2)[...,None]*np.array([-13,-14,-16])
 else:
  a+=np.exp(-((r-.70)/.05)**2)[...,None]*np.array([14,10,4])
  a[(r>.519)&(r<.529)]=[119,111,105]
  a[(r>.578)&(r<.597)&(ang>2.39)]=[180,113,62]
  a[(r>.578)&(r<.597)&(ang<-1.91)]=[180,113,62]
  a[(r>.561)&(r<.619)&(ang>1.98)&(ang<2.36)]=[132,120,118]
  a[(r>.561)&(r<.619)&(ang<-1.91)&(ang>-1.98)]=[148,128,113]
  a[(r>.953)&(abs(ang)>3.10)]=[225,219,211]
  for theta in [-1.88,-1.65,-.67,.90,1.52,1.92,2.30]:
   a-=np.exp(-((ang-theta)/.021)**2-((r-.82)/.116)**8)[...,None]*12
   a+=np.exp(-((ang-theta-.026)/.009)**2-((r-.82)/.116)**8)[...,None]*10
  a[(r>.952)&(r<.96)&(ang<1.92)&(ang>.08)]=[226,211,199]
  a[(r>.642)&(r<.69)&(ang>-2.14)&(ang<-1.54)]=[228,222,216]
 lens=np.hypot(x+.041,y+.053)
 for rr,power,width in ([(.577,74,.005),(.83,-22,.009),(.969,-41,.006)] if small else [(.624,46,.005),(.655,-23,.005),(.927,-22,.006),(.977,67,.0045)]):
  a+=power*np.exp(-((lens-rr)/width)**2)[...,None]
 a+=np.cos(ang*2.0+.76)[...,None]*4
 a+=rng.normal(0,1.25,(n,n,1))
 return a
for i,(cx,cy,rad) in enumerate([(1041,940,466),(1823,626,293)]):
 a=ring(i)
 save('ring'+str(i),a)
 patch=cv2.resize(a,(rad*2,rad*2),interpolation=3)
 y,x=np.ogrid[-1:1:2*rad*1j,-1:1:2*rad*1j]
 r=np.hypot(x,y)
 patch[r>1]=[242,237,235];patch[r<(.52 if not i else .31)]=[242,237,235]
 blur=np.zeros_like(frost,dtype='float32')
 blur[cy-rad:cy+rad,cx-rad:cx+rad]=patch-[242,237,235]
 blur=cv2.resize(cv2.GaussianBlur(cv2.resize(blur,(500,370)),(0,0),11),(W,H))
 frost=np.uint8(np.clip(frost+blur*(.255 if not i else .322),0,255))
save('aperture',base);save('vellum',frost)
# The spine label and fastener are independent of the moving frost boundary.
im=Image.new('RGB',(865,412),'#eae4de');d=ImageDraw.Draw(im)
d.rectangle((1,1,863,410),outline='#f6f3ee',width=10)
for y in (34,198,365,388):d.line((21,y,840,y),'#ac9f99',3)
d.rectangle((603,52,829,97),'#171714')
for j in range(4):d.line((747+j*23,57,757+j*23,95),'#e4cfc1',12)
v=json.load(open(A/'vectors.json'))
d.line([(655+x*.575,233+y*.575) for x,y in v['contour']],fill='#514744',width=15)
for xy in [(681,273,706,273),(693,260,693,286),(780,273,803,273)]:d.line(xy,'#514744',8)
im.save(A/'label.png')
y,x=np.ogrid[-1:1:256j,-1:1:256j];r=np.hypot(x,y);a=np.arctan2(y,x)
g=np.interp(r,[0,.33,.43,.51,.58,.65,.76,.84,.94,1],[96,156,99,176,245,250,232,203,248,215])+np.cos(a+1.0)*46+np.cos(4*a)*19
g[((abs(x+y)<.092)|(abs(x-y)<.092))&(r<.32)]-=89
save('pin',np.stack([g*.80+43,g*.8+39,g*.8+53],2))
# Local edge diffusion and an art-directed falloff for the archive.
y,x=np.ogrid[0:1:540j,0:1:960j]
for i,(cx,cy,wx,wy) in enumerate([(.48,.527,.655,.535),(.57,.615,.49,.441),(.568,.975,.60,.568),(.5,1.04,.433,.23)]):
 dist=((x-cx)/wx)**2+((y-cy)/wy)**2
 if i==0:dist+=np.maximum(0,.29-y)**2*13
 if i==1:dist+=np.maximum(0,y-.76)**2*7.3+np.maximum(0,.28-y)**2*11
 mask=np.exp(-dist**1.67*1.17)
 save('pool'+str(i),255*mask**.4545)
