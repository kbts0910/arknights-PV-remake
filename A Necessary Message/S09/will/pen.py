"""Dry pen. Four calligraphic curves, sampled pressure and jitter cadences."""
from stage import *
from Studio.layers import textures,draw
DURATION=(3588,3591,3594,3595,3596,3599,3601,3603,3606,3607,3608,3611,3613,3619,3620,3621,3624,3626,3628,3631,3632,3633,3635,3636,3637,3639,*range(3640,3661))
TRACKS=[
 ('Orbit',('M1763 714 Q1786 733 1768 728 Q1689 707 1562 591 Q1500 535 1440 456 Q1386 394 1348 340 Q1318 293 1326 289 C1404 303 1561 410 1625 495 Q1631 525 1631 546 Q1638 552 1649 530',
 'M1614 520 L1635 489 1628 535 1624 517 1611 540')),
 ('Cross',('M1294 642 Q1360 595 1430 560 Q1507 520 1572 494 Q1668 456 1726 440 Q1762 425 1774 402',
 'M1456 551 L1472 533 1495 518 1512 520 1460 549','M1677 466 L1728 428 1703 443 1670 454')),
 ('Needle',('M1577 499 Q1567 461 1583 334 Q1588 369 1597 604 L1592 574',
 'M1564 487 Q1588 493 1602 518 L1598 534 1571 494 1584 506 1595 515')),
 ('Reed',('M1415 951 C1488 778 1581 590 1704 392 L1814 155 1660 428 1707 393 1696 443 1675 486',
 'M1613 195 Q1619 171 1634 155','M1780 373 Q1790 360 1804 351'))]
# A slightly tighter path through the caption. Do not bake type into
# the crossing while the orange ink of both objects is identical.
WIDE=(SCOPE[2]-SCOPE[0],SCOPE[3]-SCOPE[1])
def stroke(spec,w,soft=.55):return shape(*spec,where=SCOPE[:2],size=WIDE,feather=soft,stroke=w)
def guides():
 tracks=[];masks=[]
 for i,(name,paths) in enumerate(TRACKS):
  t=stroke(paths,1,0.)
  span=cv.distanceTransform(np.uint8(t<.075),cv.DIST_L2,3)
  tracks.append(span)
  masks.append(fade(span,19. if i!=3 else 22.,8.))
 guides=np.stack(tracks)
 weights=np.argmin(guides,axis=0)
 return np.maximum.reduce(masks),weights
def scope(sc,n):
 plane=np.zeros((WIDE[1],WIDE[0],3),np.uint8)
 for obj,pose in sc.byframe[n]:
  x,y,s,a,r=pose
  if a<.0001:continue
  tex=textures.get(obj['file'])
  if x+tex.shape[1]*s<SCOPE[0]:continue
  draw(plane,tex,[x-SCOPE[0],y,s,a,r],132)
 return plane
def project(q,under,color):
 base=U(under)
 d=color-base
 power=np.sum(d*d,axis=2)
 pressure=clip(np.sum((U(q)-base)*d,axis=2)/np.maximum(power,1.))
 return pressure,np.sqrt(power)
def master(v,under,where):
 x,y=rectmap(SCOPE)
 a,_=project(v,under,U([73.,148.,239.]))
 b,g,r=cv.split(U(v))
 confidence=fade(r-b,19.,93.)*fade(g-b,3.,36.)*fade(r,119.,198.)
 p=clip(a*(.6+.42*confidence))
 p*=fade(p,.015,.16)
 p*=where
 # These two strokes are on top of the first caption in the same ink.
 # Define their crossing explicitly while the word HER passes through.
 restrict=(y>529)&(y<553)&(x<1567)
 lamp=np.zeros(p.shape,U)
 for line,w in [
 ('M1482 509 Q1509 540 1533 562',6),
 ('M1427 562 Q1470 544 1510 524',3),
 ('M1455 554 L1477 530 1496 520 1473 540',4),
 ('M1479 533 L1493 527 1501 520',7)]:
  lamp=np.maximum(lamp,stroke([line],w))
 p[restrict]=(p*lamp)[restrict]
 # A slight scratch at the leading end lives outside the original seed.
 p*=1.-fade(x,1332.,1317.)*fade(y,384.,352.)*fade(y,300.,324.)
 return p
def paper_tint(n,q):
 # The large white hook is on the dark coat and is bright enough to
 # obtain the pure ink level, without averaging in the paper.
 chip=q[157:205,146:209]
 high=np.percentile(chip.reshape(-1,3),98.7,axis=0)
 return clip(U(high)/255.)*255.
def white(q,under,n,centerline,allow,guide):
 dx,dy=centerline
 mat=move(dx,dy)
 press=warp(guide,mat,WIDE)
 light=paper_tint(n,q)
 meas,d=project(q,under,light)
 tolerance=cv.dilate(press,None,iterations=4)
 ok=fade(tolerance,.018,.24)
 # A sparse pressure correction on paper and a more accurate direct
 # measurement where the stroke crosses the black coat.
 x,y=rectmap(SCOPE)
 blur0=blur(press,.58)
 margin=fade(d,3.,29.)
 weight=.59+.41*margin
 white=U(under).mean(axis=2)
 estimate=U(q).mean(axis=2)
 local=fade(estimate-white,1.,max(4.,float(light.mean()*.075)))
 measured=meas*ok*allow
 pure=fade(np.abs(estimate-light.mean()),22.,3.)
 core=np.maximum(fade(press,.29,.71),pure*.1)*blur0
 corrected=clip(measured*weight+(1.-weight)*core)
 corrected*=np.maximum(fade(meas,.04,.39),fade(blur0,.06,.35))
 corrected*=np.maximum(fade(d,1.,7.),fade(blur0,.1,.55))
 correction=fade(d,24.,110.)
 corrected=corrected*(1.-correction)+measured*correction
 # Do not remove the white arc as the caption flies over it.
 strip=(y>=529)&(y<552)&(x>1333)&(x<1767)
 corrected[strip]=press[strip]
 if n>=3651:
  dosage=fade(float(n),3651.,3659.)
  corrected=corrected*(1.-dosage)+press*dosage
 return corrected,light
def build():
 sc=scene(PARTS)
 p=Plan();allow,idx=guides();rows=[]
 vib=np.loadtxt(str(QA/'pressure.csv'),delimiter=',')
 master0=vib[0,2:4]
 for n,v in grab(DURATION):
  ref=v[box(SCOPE)]
  floor=scope(sc,n)
  shake=vib[vib[:,0]==n][0,2:4]-master0
  if n==3588:
   guide=master(ref,floor,allow)
   ink=guide;color=U([76.,150.,237.])
   put(QA/'pen_master.png',u8(guide*255.))
  else:
   ink,color=white(ref,floor,n,shake,allow,guide)
  partition=warp(idx.astype('uint8'),move(*shake),WIDE,False,cv.INTER_NEAREST)
  i=DURATION.index(n)
  out=DURATION[i+1]-1 if i+1<len(DURATION) else LAST
  for j,(name,_) in enumerate(TRACKS):
   track='Pen.'+name+'.'+str(n)
   coverage=ink*U(partition==j)
   ref0=save(track,paint(color,coverage))
   p.expose(track,ref0,16.12+j*.09,n,out,*SCOPE[:2],role='calligraphy',stroke=name)
  created=u8(U(floor)*(1.-ink[:,:,None])+color*ink[:,:,None])
  err=U(cv.absdiff(ref,created))
  rows.append([n,*color,ink.sum(),err.mean(),np.mean(err[ink>.23])])
  if n in (3588,3591,3596,3613,3633,3643,3650):
   dump('pen%d'%n,np.hstack([ref,created]))
   dump('alpha%d'%n,u8(ink*255.))
  if n%4==0 or n in (3588,3591,3651):print('stroke',n,np.round(rows[-1][1:],2),flush=True)
 np.savetxt(str(QA/'pen_values.csv'),rows,fmt='%.4f',delimiter=',')
 p.finish('pen')
if __name__=='__main__':build()
