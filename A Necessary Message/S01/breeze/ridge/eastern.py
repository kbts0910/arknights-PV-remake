"""Long and short arcs over the white sky.
Coordinates in this exposure sheet have their origin at (1290,256).
All contours have independent pressure, tone and timing. The sword,
grip, walker and contact poses are insulated by an explicit holdout.
"""
from quill import *
EAST=(1290,0,1920,358)
# Each entry has an exposure, editable name, ink family, dark and light
# pressure, then one or more pieces of a contour on the long-shot paper.
GESTURES=[
 (75,'Wake','ink',1.,.2,
  'M505 128 L572 68 644 65 648 300 531 328 501 304 Q572 229 590 191 L576 137 527 158Z'),
 (81,'Spark','ink',1.,0.,
  'M324 112 L375 116 Q392 146 350 190 L311 173 Q333 148 324 112Z'),
 (90,'Mist','smoke',.99,0.,
  'M329 82 L436 120 Q457 229 323 304 L250 294 Q352 230 329 82Z',
  'M233 47 L282 77 302 148 257 186 235 146Z'),
 (93,'Mist','smoke',1.,0.,
  'M356 45 L453 112 Q431 218 326 278 L300 277 Q371 198 356 45Z',
  'M245 42 L297 42 312 153 242 181Z'),
 (93,'Needles','ink',.81,0.,
  'M571 147 L633 71 638 185 550 228Z'),
 (96,'Crescent','ink',.99,0.,
  'M510 91 Q539 78 560 88 L560 134 541 135 517 111Z'),
 (96,'Needles','ink',.95,.22,
  'M562 28 L632 24 634 121 587 109Z'),
 (106,'Shard','ink',1.,0.,
  'M275 145 L310 107 382 75 403 94 312 141Z',
  'M515 7 L563 17 579 62 544 165 496 144Z'),
 (106,'Fan','ink',1.035,0.,
  'M280 223 Q326 156 422 150 L418 171 472 213 388 277 Q316 259 280 223Z'),
 (106,'Wing','ink',1.03,.44,
  'M373 280 Q386 249 440 205 Q532 188 556 163 L563 220 528 251 450 304 417 302Z',
  'M510 180 L558 121 577 130 552 189Z'),
 (109,'Crescent','ink',1.,0.,
  'M461 90 Q502 54 522 102 L503 138 492 95Z'),
 (109,'Spark','ink',.97,0.,
  'M272 115 L320 119 310 193 268 236 238 221 247 174Z'),
 (112,'Crown','ink',1.,.44,
  'M436 -8 L643 -8 647 67 C597 24 517 46 457 87Z'),
 (115,'Lift','smoke',.94,0.,
  'M248 199 Q318 202 294 251 L222 263 229 243Z'),
 (131,'Bough','ink',1.,.59,
  'M471 -8 L642 -10 645 102 578 152 525 171 499 143 Q529 101 471 -8Z'),
 (137,'Spark','ink',1.,0.,
  'M148 142 L212 145 205 193 167 226 141 191Z'),
 (149,'Blush','red',1.,0.,
  'M538 216 L582 182 607 213 596 254 547 248Z'),
 (152,'Lift','smoke',.78,0.,
  'M367 270 L447 260 458 300 435 349 394 311Z'),
 (162,'Shear','ink',.79,.65,
  'M392 -8 L456 -11 490 76 445 191 391 204 427 97Z',
  'M601 147 L639 53 645 214 582 251Z'),
 (168,'Spray','smoke',1.,0.,
  'M460 75 Q558 88 632 144 L629 278 564 335 Q495 239 460 75Z'),
 (172,'Rush','ink',1.,.63,
  'M341 197 Q406 90 430 64 L459 56 454 91 503 91 Q463 174 389 203 L277 233Z'),
 (172,'Reed','ink',1.04,.44,
  'M274 247 Q370 239 458 180 L492 150 517 165 551 211 C537 282 438 308 337 331Z',
  'M277 242 Q424 209 469 170 L426 249 353 267Z',
  'M296 279 L431 244 423 292 339 333Z'),
 (174,'Kindle','ink',.89,.38,
  'M328 245 Q375 241 390 194 L420 213 389 267 330 257Z'),
 (177,'Bough','smoke',1.,.69,
  'M370 122 L460 -8 550 -9 574 55 Q506 145 404 158Z',
  'M428 163 C533 119 556 65 566 14 L626 58 Q590 174 437 201Z'),
 (181,'Flash','ink',1.,0.,
  'M122 146 L161 146 166 182 126 201 114 182Z'),
 (181,'Bark','ink',.72,.83,
  'M378 101 L463 118 392 264 326 258 339 201Z'),
 (187,'Spark','smoke',1.,0.,
  'M52 193 Q138 188 93 242 L42 270Z'),
 (187,'Mist','smoke',.65,0.,
  'M520 93 L551 83 558 111 504 136Z'),
 (190,'Spur','ink',.92,0.,
  'M242 143 L311 134 298 215 252 242 214 234 250 180Z',
  'M216 155 L247 139 275 145 232 198Z'),
 (190,'Break','smoke',.97,0.,
  'M77 255 L152 249 160 315 95 302Z',
  'M330 224 L372 255 362 266 323 245Z',
  'M489 258 L575 268 566 287 498 280Z'),
 (197,'Spark','ink',1.,0.,
  'M85 209 L106 165 Q146 181 130 224 L104 239Z',
  'M77 247 L122 245 117 311 74 302Z'),
 (202,'Spark','ink',1.,0.,
  'M85 162 L142 175 123 209 78 227Z'),
 (206,'Spark','ink',1.,0.,
  'M59 191 Q119 187 117 213 L96 244 52 264Z'),
 (206,'Shear','ink',.76,.44,
  'M282 121 L351 119 325 228 277 235Z',
  'M261 293 L308 274 334 314 320 343Z'),
 (209,'Shear','ink',.85,.31,
  'M278 91 L324 60 350 86 318 126Z',
  'M267 159 L316 142 335 206 309 273 269 285Z'),
 (212,'North','ink',.98,.12,
  'M170 112 L234 34 279 12 283 -8 364 -8 350 43 253 70Z',
  'M278 141 L331 91 363 100 310 167Z'),
 (212,'Edge','smoke',1.,0.,
  'M535 150 L618 124 645 197 634 306 568 316 Q601 224 535 150Z'),
 (215,'Under','ink',1.,0.,
  'M252 204 Q266 187 311 187 L303 234 276 236Z')]
# Very fine, interrupted points in the falling ink above the sword.
# Its tip separates from the crossguard in this held pan.
def motepoint(n):
 x=float(np.interp(n,[65,90,106,137,166,190,215],[304,248,211,143,81,34,-18]))
 y=float(np.interp(n,[65,90,106,137,166,190,215],[40,63,65,85,98,117,120]))
 return int(round(x)),int(round(y))
for n in POSES:
 if not 65<=n<=206 or n==90:continue
 x,y=motepoint(n)
 # Two staggered bristles. They briefly spread in the rising wash.
 path=f'M{x-14} {y-13} L{x+10} {y-13} {x+21} {y+14} {x+5} {y+38} {x-14} {y+36}Z'
 shapes=[path]
 if n==81:shapes.append(f'M{x+6} {y+15} L{x+51} {y+20} {x+49} {y+44} {x+9} {y+32}Z')
 if n==84:shapes.append(f'M{x-18} {y-30} L{x+22} {y-25} {x+30} {y+44} {x-20} {y+39}Z')
 GESTURES.append((n,'Mote','ink',.88,0.,*shapes))
ACTIVE={n for n,*_ in GESTURES}
def holdout(n):
 safe=motionmask(n)
 for k in range(n+1,DUR[n]+1):safe=np.minimum(safe,motionmask(k))
 return safe
def wet(src,plane,rect,softmask,mode,n,weights):
 # Recover ink coverage in the direction of a chosen local pigment.
 # No facial or landscape RGB samples are printed to the cel.
 r=slice0(rect)
 ref=intensity(src[r]);base=intensity(plane[r])
 gain=float(np.interp(n,[56,99],[.005,.994]))
 if n>=100:gain=1.
 delta=base-ref
 z=grain(rect,n+400)
 ink={'ink':[12.,8.,6.],'smoke':[56.,46.,39.],'red':[63.,53.,137.]}[mode]
 body=U(ink)+z[:,:,None]*4.
 paper=U([232.,230.,228.])+z[:,:,None]*2.7
 body*=gain;paper*=gain
 a=unit(delta/np.maximum(base-intensity(body),gain*25.))
 b=unit(-delta/np.maximum(intensity(paper)-base,gain*22.))
 # Broken contours may be very pale. Keep isolated, high-frequency
 # strokes while reducing the low-contrast dust from the two papers.
 ridge=blur(ref,3.8)-ref
 factors=[]
 for d,g in ((delta,ridge),(-delta,-ridge)):
  shape=fade(g,1.15*gain,10.5*gain)
  broad=fade(d,8.*gain,33.*gain)
  shape=np.maximum(shape,broad)
  factors.append((.23+.77*shape)*fade(d,2.5*gain,11.*gain))
 a*=factors[0]*weights[0]
 b*=factors[1]*weights[1]
 pigment0=np.where((delta>0.)[:,:,None],body,paper)
 alpha=(a+b)*softmask*unit(1.01+z*.024)
 return pigment(pigment0,alpha)
def east(sheet,n,src,base):
 if n not in ACTIVE:return
 safe=holdout(n)
 under=base.copy()
 for k,name,mode,black,white,*paths in GESTURES:
  if k!=n:continue
  m=stroke(EAST,*paths,soft=1.42,local=True)
  m*=safe[slice0(EAST)]
  if n==75:
   x,y=field((0,0,630,358))
   m*=np.maximum(fade(x,535.,571.),fade(y,181.,210.))
  if n==109:
   x,y=field((0,0,630,358))
   # Spare the exposed edge of the blade in this shot.
   m*=1.-.48*fade(y,162.,187.)*fade(x,296.,270.)
  tex=wet(src,under,EAST,m,mode,n,(black,white))
  if np.count_nonzero(tex[:,:,3]>8)<9:
   print('dry',name,n,flush=True);continue
  sheet.stamp(name,EAST,tex,n,category='weather')
  draw(under,tex,[EAST[0],EAST[1],1.,1.,0.],256)
def check():
 check=[75,81,90,93,106,109,112,131,137,149,168,172,177,181,187,197,202,206,212]
 sheet=Sheet('draft')
 view=[]
 for n,v in grab(check):
  b=render(n)
  east(sheet,n,v,b)
  old=render(n,False)
  q=sheet.render(n,b)
  scope=slice0(EAST)
  before=cv.absdiff(v[scope],old[scope]);after=cv.absdiff(v[scope],q[scope])
  print(n,'MAE',np.round([before.mean(),after.mean()],3),flush=True)
  x0=1290 if n in (137,172,181,187,197,202,206,212) else 1440
  roi=(x0,0,1920,334)
  view.append(np.hstack([block(t[slice0(roi)],n,w=471)for t in [v,old,q]]))
  if len(view)==3 or n==check[-1]:
   jpeg('triptych'+str(n),np.vstack(view));view=[]
if __name__=='__main__':check()
