"""Near-plane brush birds. Chart the wing poses as independent, intentionally held ink cels."""
from cut import *
# Extents use the wide source with y=0 at original row 256. The descending bird is
# clipped by the moving aperture, never remapped to a different frame rate.
# Covey, scarlet wash, speed lines and the nearest raven cross on independent planes.
TIMING=[606,609,612,615,616,618,622,624,627,631,634,638,641,643,647,649,652]
CUES={
606:[
 ('Flare',1095,328,1258,575),('Red',315,54,427,208),('Ruby',1412,115,1571,227),
 ('Near',0,144,145,296),('Far',500,5,595,84),('Tail',1116,-10,1350,146),
 ('Chip',502,306,555,393),('Feather',1276,477,1440,575)],
609:[
 ('Red',229,12,389,182),('Ruby',1334,-15,1491,69),('Near',0,17,86,189),
 ('Far',497,234,572,338),('Chip',741,520,819,566)],
612:[('Near',0,-9,149,285),('Far',496,269,608,362),('Chip',670,493,772,571)],
615:[('Near',0,-10,193,263)],
616:[('Near',0,36,190,181),('Far',501,219,663,358),('Chip',587,483,712,573)],
618:[
 ('Near',81,21,297,194),('Far',542,207,700,346),
 ('Fore',0,313,278,577,'0,399 33,370 54,337 128,341 154,377 120,434 99,476 146,471 240,432 269,478 156,556 64,574 0,574'),
 ('Chip',515,462,710,579),('Tail',1800,363,1920,579)],
622:[('Near',166,135,364,328),('Far',572,245,725,374),('Chip',427,484,589,580)],
624:[
 ('Near',294,62,544,280,'294,197 365,170 370,113 402,74 458,92 457,145 521,123 520,179 460,225 446,252 378,270 311,217'),
 ('Far',613,202,784,335),('Fore',0,430,368,595,'0,453 53,448 77,504 170,505 309,519 371,578 0,580'),
 ('Chip',368,485,507,578),('Tail',0,101,60,394)],
627:[
 ('Fore',6,157,459,573,'15,215 48,194 145,190 231,195 265,177 297,158 372,173 424,200 371,282 383,406 440,530 393,559 321,527 268,444 229,327 207,309 79,290 26,273'),
 ('Near',454,257,640,428),('Far',652,278,786,421),('Chip',255,512,374,578),
 ('Swirl',955,450,1100,578)],
631:[
 ('Fore',320,-46,752,235,'352,-38 458,-38 510,69 591,105 663,104 731,144 702,198 624,217 556,181 430,192 361,115'),
 ('Near',594,214,739,411,'604,305 635,256 695,242 722,277 710,309 737,344 724,386 693,406 634,386'),
 ('Far',697,286,817,418,'699,342 734,306 775,286 790,331 816,359 731,408 718,367'),
 ('Chip',390,366,581,553),('Tail',0,44,99,309),('Wing',1811,396,1920,570),
 ('Flake',1509,-31,1656,59),('Ripple',178,526,269,587)],
634:[
 ('Fore',488,-49,869,213,'492,-43 578,-43 619,8 696,55 798,92 850,148 812,193 581,135 503,59'),
 ('Near',148,197,271,387),('Far',252,241,359,386),('Chip',635,427,754,592),
 ('Tail',724,421,847,588)],
638:[
 ('Fore',523,2,863,255,'533,28 615,43 737,39 784,64 796,125 843,226 778,251 720,206 674,133 598,117 538,82'),
 ('Near',1612,32,1920,270,'1617,90 1733,93 1770,37 1857,48 1920,113 1920,270 1845,209 1772,153 1694,158 1610,112'),
 ('Chip',392,420,591,581),('Tail',815,476,929,586),('Far',681,-56,767,56),
 ('Fleck',1536,162,1621,284)],
641:[
 ('Fore',704,-52,893,212,'731,77 807,-49 875,-38 866,46 868,101 891,169 845,211 761,168'),
 ('Far',849,59,1044,263,'845,128 940,74 998,113 1042,261 984,229 934,167 879,211'),
 ('Near',1627,-45,1832,101),('Chip',1773,292,1920,438)],
643:[
 ('Near',0,11,99,131),('Fore',751,213,957,444,'751,307 825,279 885,224 957,235 942,301 929,440 892,436 864,353 857,319 762,337'),
 ('Swirl',951,208,1202,497,'965,261 1065,225 1139,206 1187,273 1190,414 1133,344 1070,360 1037,497 990,423'),
 ('Ruby',1143,45,1634,374,'1156,188 1240,74 1331,75 1455,132 1567,215 1632,303 1471,374 1329,301'),
 ('Wing',1764,304,1920,481),('Chip',1630,150,1756,284),('Far',721,-59,907,98),
 ('Tail',988,-62,1243,135),('Smudge',358,76,480,205)],
647:[
 ('Near',0,488,186,608),('Far',99,261,270,415),('Flake',353,-62,487,67),
 ('Wing',473,-65,671,31),('Tail',828,-65,947,34),('Fore',926,272,1100,480),
 ('Chip',1021,67,1181,246),('Shadow',1163,136,1346,257),
 ('ChipB',780,246,887,369),('Fleck',1635,43,1773,159),('FleckB',1618,343,1804,487)],
649:[
 ('Near',776,505,945,615),('Tail',739,-78,831,79),('Flake',630,23,771,122),
 ('Far',417,177,535,300),('Fore',842,85,1104,226,'848,99 899,88 954,116 1050,166 1103,222 1010,213 926,162'),
 ('Chip',1129,217,1310,439),('Fleck',1570,222,1761,380),('Wing',891,-17,960,60)]}
DEPTH={'Fore':22,'Near':20,'Swirl':20.2,'Far':18,'Chip':16,'Tail':15.8,'Flare':21,'Ruby':23,'Wing':19,'Shadow':14}
def sky(n,l,t,w,h):
 x,y=np.meshgrid(np.arange(l,l+w),np.arange(t,t+h))
 a=np.interp(n,[606,609,612,615,618,622,624,627,631,638,643,647,649,652],[222.,223.,224.,226.,231.,235.,238.,241.,243.,243.,238.,239.,237.,238.])
 rim=maskfade(abs(x-962),557,981)
 col=a-(4 if n<620 else 8)*rim
 if 609<=n<=631:
  offset=np.interp(n,[609,612,615,618,622,624,627,631],[72,48,20,0,-5,15,52,107])
  drop=np.interp(n,[609,612,615,618,622,624,627,631],[.10,.4,.57,.78,.97,1.,.89,.9])
  back=maskfade(y,362+.26*x+offset,415+.22*x+offset)*maskfade(x,607,0)
  col-=drop*98*back
 return np.dstack([col+1,col,col-2]).astype(U)
def sprite(n,im,item):
 tag,l,t,r,b,*points=item
 tile=clearbars(im[TOP+t:TOP+b,l:r],n,t)
 h,w=tile.shape[:2]
 base=sky(n,l,t,w,h)
 y=tile[:,:,1].astype(U)
 red=tile[:,:,2].astype(U)-y
 blue=tile[:,:,0].astype(U)-y
 support=np.ones_like(y)
 if points:
  guide=[tuple(np.float32(q.split(','))-[l,t]) for q in points[0].split()]
  support=window((h,w),guide,3.4)
 else:
  x,y0=np.meshgrid(np.arange(w),np.arange(h))
  edge=float(min(h,w)*.18)
  if l>0:support*=maskfade(x,0,edge)
  if r<W:support*=maskfade(w-x,0,edge)
  support*=maskfade(y0,0,edge)*maskfade(h-y0,0,edge)
 d=base[:,:,1]-y
 # Reject ink dust belonging to the stationary frame. Locate the suspended
 # feathers with chroma as well as local value, then gate the thin tips.
 if n>=618:
  a=blur(d,1.4)
  clean=blur(np.maximum(red,blue-.9),1.4)
  if n>=624:
   broad=blur(d,4.7)
   wet=maskfade(clean,2.,6.7)
   if n<643:
    core=maskfade(a,18.,53.)
    gate=maskfade(broad,13.,30.)
   else:
    core=maskfade(a,46.,95.)
    gate=maskfade(broad,29.,71.)
   if tag=='Ruby':
    wet=maskfade(clean,.6,5.2);gate=maskfade(broad,8,24)
   if tag in ('Tail','Swirl') and n==643:gate=maskfade(broad,5,21)
   if n==649 and tag=='Chip':wet=maskfade(clean,2.,4.8)
   hold=np.maximum(np.maximum(wet,gate),core)
   wing=cv.dilate(hold,None,iterations=3)
   support*=clip(.06+.94*wing)
   # The sword and the crest are redrawn separately. Knock out a pixel
   # if its only structure is the high frequency stationary grain.
   if n>=640:
    neutral=maskfade(a,35,96)*maskfade(clean,2,6)
    keep=maskfade(blur(d,2.8),34,63)
    smoke=.85 if tag in ('Tail','Swirl','Ruby') else .38
    support*=clip(np.maximum(np.maximum(wet,keep),smoke+.62*neutral))
 if n>=627 and tag in ('Fore','Near'):
  core=maskfade(blur(d,1.35),47,105)
  roots=blur(maskfade(blur(np.maximum(red,blue),1.3),3.7,11.),2.1)
  support=clip(support*(1.+.38*core+.31*roots))
 lo,hi=(5.8,54) if n<625 else (11.4,67)
 if tag in ('Swirl','Tail','Chip') and n<=643:lo-=2.
 out=unmix(tile,base,support,lo=lo,hi=hi)
 # Avoid isolated rectangular edge fragments in letterbox rows.
 if np.count_nonzero(out[:,:,3]>16)<14:return
 return out
def animate(q):
 for n,im in wide(list(CUES)):
  for i,item in enumerate(CUES[n]):
   tag,l,t,*_=item
   out=sprite(n,im,item)
   if out is None:continue
   ref=write('flight_%s_%03d'%(tag,n),out)
   end=TIMING[TIMING.index(n)+1]-1
   z=DEPTH.get(tag,17)+i*.008
   if n==618:keys=[at(618,l,t),at(620,l,t),at(621,l,t,a=.53)]
   elif n==622:keys=[at(621,l,t,a=.51),at(622,l,t),at(623,l,t)]
   elif n==616 and tag!='Near':keys=[at(615,l,t),at(617,l,t)]
   else:keys=[at(k,l,t) for k in spans(n,end)]
   q.place('R%02d_%s_%03d'%(int(z),tag,n),ref,z,keys)
if __name__=='__main__':
 q=Plan();animate(q);q.finish('flock')
