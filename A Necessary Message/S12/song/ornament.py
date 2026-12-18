"""Copperplate borders. A common measured mirror, local hand paths, and
stipple density solved against the separately reassembled painting."""
from origin import *
AREA=(1060,0,1844,1080)
LOOP=(1100,66,1732,965)
MASTER=[4418,4420,4424,4427,4433,4437,4448,4454,4458,4460,4461,4466,4469,4475,4481,4487,4492,4497,4505,4511]
def side(a,q):return a if q==1 else a[:,::-1]
def mirrorpose(n):
 rows=transforms()
 s,dx,dy=rows[freeze(n)]
 return sr(s,960.-s*960.+dx,dy)
@lru_cache(1)
def transforms():
 return {int(n):(s,dx,dy) for n,s,dx,dy,c in np.loadtxt(str(QA/'ornaments.csv'),delimiter=',')}
def iron(n,q):
 # Sky to the west is warmer than the lamp, and the black thorns turn
 # warm in the last eight exposures under the orange light.
 instant=[4417,4429,4446,4468,4471,4478,4496,4502,4511,4517,4518,4520]
 right=[[46,38,32],[47,40,34],[53,45,37],[55,47,41],[52,46,43],[59,53,54],
  [62,55,54],[64,58,57],[67,62,65],[69,64,68],[50,49,53],[54,49,53]]
 left=[[51,39,33],[53,43,35],[56,47,38],[59,49,40],[57,48,39],[62,55,53],
  [63,57,56],[70,62,57],[72,62,59],[73,68,62],[64,59,58],[64,59,58]]
 return U([np.interp(freeze(n),instant,row) for row in np.asarray(right if q==1 else left).T])
@lru_cache(1)
def shape0():
 h=wh(LOOP)
 body=silhouettes([
  (46,['M1307 173 C1378 191 1376 303 1332 326 Q1282 340 1314 456',
    'M1190 344 Q1239 263 1313 372',
    'M1366 375 C1403 285 1476 297 1519 350',
    'M1401 346 Q1455 393 1409 443',
    'M1485 215 Q1553 261 1549 374']),
  (36,['M1485 301 Q1529 335 1510 402','M1483 430 Q1519 506 1451 591 Q1481 537 1577 542 Q1640 520 1601 432',
    'M1362 472 C1415 520 1380 644 1457 704',
    'M1310 554 C1352 640 1537 657 1622 599',
    'M1555 631 C1656 734 1602 864 1568 928']),
  (66,['M1364 469 L1419 547 1478 459 1544 513 1581 523',
    'M1453 698 L1514 658 1597 715']),
  (31,['M1350 422 L1319 470 1273 484 1319 451Z','M1268 456 Q1348 460 1362 402',
     'M1472 640 Q1562 686 1533 600 L1594 668',
     'M1340 520 Q1373 619 1435 615'])],LOOP,3.2)
 body=np.maximum(body,shape('M1354 459 L1408 409 1448 467 1486 434 1528 475 1602 518 1514 554 1455 522 1418 543 1408 626Z',
  'M1377 593 L1436 699 1515 659 1610 719 1546 614 1475 669Z',feather=2.,where=LOOP[:2],size=h))
 return body
def stencil_exposure(q,n,v,z,tm):
 # Use only the component of the colour vector aligned with dark ink.
 # A confidence gate suppresses the amber title where strokes cross.
 m=chain(tm,move(*LOOP[:2]))
 a=warp(side(z,q),m,wh(LOOP),True)
 b=warp(side(v,q),m,wh(LOOP),True)
 ink=iron(n,q)
 pressure,contrast=density(a,b,ink)
 diff=U(gray(a))-U(gray(b))
 B,G,R=cv.split(U(b))
 valid=fade(contrast,12.,71.)*fade(R-B,103.,32.)
 valid*=fade(R-G,71.,22.)
 value=pressure*fade(diff,1.,11.)
 value*=fade(U(gray(b)),192.,62.)*.72+.28
 return value,valid
def assemble():
 sc=scene(['wide','air','wind'])
 surface=np.zeros((wh(LOOP)[1],wh(LOOP)[0]),U)
 weight=surface.copy();peak=surface.copy()
 for n,v in grab(MASTER):
  z=sc.render(n)
  for q in (1,-1):
   d,w=stencil_exposure(q,n,v,z,mirrorpose(n))
   surface+=w*d;weight+=w;np.maximum(peak,w*d,peak)
  print('ornament',n,flush=True)
 avg=surface/(weight+.068)
 g=(.84*avg+.23*peak)*shape0()
 g*=fade(g,.039,.17)
 g=clip(g)
 put(QA/'vine.png',u8(255.*g))
 grid(cv.cvtColor(u8(255.*g),cv.COLOR_GRAY2BGR),'vine',LOOP,50,788)
 dump('vine_pressure',cv.cvtColor(u8(255.*g),cv.COLOR_GRAY2BGR))
@lru_cache(1)
def repeated():return U(load('vine.png'))/255.
if __name__=='__main__':assemble()
