"""Trace the painted capital punches independently of the small captions."""
from letters import *
RUBY=[66,76,229]
PUNCHES={
 'O1':(23,214),'N1':(214,310),'E1':(310,470),
 'D':(536,704),'R1':(704,790),'O2':(790,969),'P':(969,1080),
 'O3':(1152,1341),'F':(1341,1438),
 'R2':(1514,1616),'A':(1616,1723),'I':(1723,1754),'N2':(1754,1856),
 'T1':(125,255),'H':(255,381),'E2':(381,591),
 'S':(1107,1223),'T2':(1223,1339),'O4':(1339,1567),'R3':(1567,1694),'M':(1694,1854)}
WORDS={'ONE':['O1','N1','E1'],'DROP':['D','R1','O2','P'],'OF':['O3','F'],'RAIN':['R2','A','I','N2'],'THE':['T1','H','E2'],'STORM':['S','T2','O4','R3','M']}
ORIGIN_Y=398
HIGH=681
HEIGHT=HIGH-ORIGIN_Y
FRAMES={'ONE':[3299,3300,3301,3305,3307,3310,3312,3314,3317,3318,3319,3320],
 'DROP':[3311,3313,3314,3315,3317,3318,3319,3320],
 'OF':[3316,3317,3318,3319,3320,3322,3323],
 'RAIN':[3318,3319,3320,3322,3323,3324,3325],
 'THE':[3366,3368,3371,3373,3375,3378,3380,3382,3385,3386,3387,3388,3392],
 'STORM':[3379,3380,3381,3382,3383,3384,3385,3386,3387,3388,3392,3393,3395]}
def era(w):return 0 if w in ('ONE','DROP','OF','RAIN') else 1
def anchor(w):return 3319 if not era(w) else 3382
def interval(w):
 return PUNCHES[WORDS[w][0]][0],PUNCHES[WORDS[w][-1]][1]
def band(n,margin=0):
 return red(n)[ORIGIN_Y-TOP-margin:HIGH-TOP+margin]
def place_stamp(word,n,margin=53):
 l,r=interval(word)
 j=anchor(word)
 x0=max(l,1241 if word=='STORM' else 0);x1=r
 x,y,s=shift(band(j)[18:255,x0:x1],warp(band(n),move(x0-margin,-25),(x1-x0+2*margin,323),True))
 return x-margin,y-43.,s
def manual_s():
 # The top loop and lower serif cross the red light on the thumb for most of the shot.
 l,r=PUNCHES['S']
 paths=['M279 47 L279 65 Q302 64 314 91 L324 77 327 77 Q310 116 305 157 L300 157 305 121 Q309 76 279 69 L281 78 274 69 C249 69 243 92 250 114 C258 139 280 157 303 179 Q329 202 329 229 Q329 269 298 282 Q260 295 239 259 L228 266 226 264 242 194 246 194 Q235 249 255 272 Q276 290 298 271 C317 250 312 225 298 207 L255 165 Q221 128 236 91 Q246 69 270 66Z']
 return shape(*paths,where=(l-892,ORIGIN_Y-366),size=(r-l,HEIGHT),feather=.62)
def letter_t():
 l,r=PUNCHES['T2']
 return shape('M1233 435 L1283 436 1330 436 1332 527 1329 527 C1324 456 1318 439 1293 441 L1292 626 Q1293 644 1310 644 L1310 647 1255 647 1255 644 Q1273 644 1273 625 L1272 442 Q1237 437 1236 527 L1233 527Z',where=(l,ORIGIN_Y),size=(r-l,HEIGHT),feather=.88)

def hairlines():
 specs={
 "A":"M1606 642 Q1629 644 1632 624 L1666 434 1671 434 1709 622 Q1712 642 1722 643 L1722 646 1689 646 1689 643 Q1697 642 1694 626 L1663 471 1637 619 Q1633 643 1648 643 L1648 646 1606 646Z",
 "I":"M1715 433 L1752 433 1752 436 Q1745 437 1745 447 L1745 627 Q1745 642 1752 642 L1752 646 1714 646 1714 643 Q1730 642 1730 624 L1730 456 Q1730 435 1715 436 Z",
 "N2":"M1746 434 L1770 434 1823 582 1826 466 Q1826 441 1814 440 L1814 437 1844 437 1844 440 Q1833 440 1833 458 L1833 645 1825 645 1768 487 1767 617 Q1767 641 1780 641 L1780 645 1750 645 1750 641 Q1759 641 1759 624 L1759 454 Q1759 436 1746 435Z"}
 l,r=interval('RAIN')
 return shape(*specs.values(),where=(l,ORIGIN_Y),size=(r-l,HEIGHT),feather=.85)

def clean(word):
 l,r=interval(word)
 q=[];exposure=[]
 for n in FRAMES[word]:
  x,y,score=place_stamp(word,n,36)
  plate=warp(band(n),move(l+x,y),(r-l,HEIGHT),True,cv.INTER_LINEAR)
  obsc=white_ink(n,(l,ORIGIN_Y,r,HIGH))
  occlusion=warp(obsc,move(x,y),(r-l,HEIGHT),True)
  visible=occlusion<.093
  q.append(plate);exposure.append(visible)
 v=np.asarray(q);accepted=np.asarray(exposure)
 confidence=accepted.sum(axis=0)
 valid=np.sort(np.where(accepted,v,255),axis=0)
 idx=np.maximum(0,np.rint((confidence-1)*.72)).astype('int32')
 master=np.take_along_axis(valid,idx[None],axis=0)[0]
 dead=np.uint8(confidence<1)
 if dead.any():master=cv.inpaint(master,dead,3,cv.INPAINT_NS)
 a=master.astype(U)/255.
 x,y=rectmap((l,ORIGIN_Y,r,HIGH))
 a*=fade(y,413.,429.)*fade(y,665.,652.)
 a*=fade(x,l+1.,l+5.)*fade(x,r-1.,r-5.)
 if word=='RAIN':
  part=hairlines()
  a=np.where(x>1619,.20*a+.80*part,np.maximum(a,part))
 if word=='THE':a*=fade(x,590.,578.)
 if word=='DROP':a*=1.-fade(x,1075.,1052.)*fade(x,1040.,1052.)*fade(y,543.,568.)
 if word=='STORM':
  l0,r0=PUNCHES['S'];a[:,l0-l:r0-l]=manual_s()
  l0,r0=PUNCHES['T2'];a[:,l0-l:r0-l]=letter_t()
  a*=1.-fade(x,1333.,1361.)*fade(x,1468.,1363.)*fade(y,631.,668.)
 a=clip((a-.026)*1.073)
 a=clip(a+.24*(a-blur(a,1.26)))
 return a
def make():
 masters={};images=[np.zeros((HEIGHT,1920),U) for _ in range(2)]
 for word,group in WORDS.items():
  m=clean(word);l,r=interval(word)
  images[era(word)][:,l:r]=m
  for code in group:
   s,t=PUNCHES[code];masters[code]=m[:,s-l:t-l]
  d=np.round([place_stamp(word,n)[:2] for n in FRAMES[word]],2)
  print(word,np.round(d.min(0),2),np.round(d.max(0),2),flush=True)
 np.savez_compressed(str(QA/'rubies.npz'),**masters)
 dump('punches',u8(np.vstack(images)*255.))
@lru_cache(1)
def punches():
 p=np.load(str(QA/'rubies.npz'))
 return {k:p[k] for k in p.files}
def wordplate(label):
 return np.hstack([punches()[q] for q in WORDS[label]])
if __name__=='__main__':make()
