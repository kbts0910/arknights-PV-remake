"""Bristle registration, flying weather at the left margin and the lower
ink arc. Each exposure has its own contour, pigment pressure and texture."""
from streamer import *
LEFT={
 316:((0,113,149,438),'M-5 126 Q68 132 111 148 Q138 177 106 269 L70 384 42 408 33 362 -6 426Z'),
 321:((0,308,112,560),'M-2 329 Q33 347 54 352 Q87 390 60 478 Q46 490 11 571 L-4 565Z'),
 337:((0,253,92,535),'M-6 284 L37 294 66 331 Q84 388 48 444 L-5 503Z'),
 343:((0,239,123,560),'M-6 268 L64 276 Q98 298 83 371 L41 465 77 566 -6 575Z'),
 349:((0,325,64,560),'M-6 345 L35 370 Q51 431 22 494 L-9 536Z')}
SKY={
 319:((791,62,929,163),'M803 87 L830 91 840 136 818 129Z','M843 79 Q867 63 894 79 L912 115 Q882 143 875 130Z'),
 321:((820,56,935,155),'M842 91 Q874 48 905 91 L910 133 876 138Z'),
 343:((1027,14,1121,117),'M1053 91 Q1066 76 1074 30 L1105 59 1093 99Z')}
def air(sheet,n,src,base):
 if n in LEFT:
  rect,path=LEFT[n]
  mask=stroke(rect,path,soft=2.35)
  # Unlike the dark stone, the sky is lit almost uniformly. Set a cool
  # tone that becomes a little warmer where the load thins.
  x,y=field(rect)
  v=intensity(src[slice0(rect)])
  target=220.7+2.*fade(y,547.,268.)
  value=target-v
  pressure=fade(value,2.4,18.)
  dry=fade(v,72.,192.)
  ground=U([26.,19.,16.])+dry[:,:,None]*U([16.,18.,20.])
  ground+=grain(rect,n)[:,:,None]*5.1
  black=unit(value/np.maximum(target-intensity(ground),10.))
  a=mask*pressure*black*unit(1.02+.032*grain(rect,n+1))
  sheet.stamp('West',rect,pigment(ground,a),n)
 if n in SKY:
  rect,*path=SKY[n]
  mask=stroke(rect,*path,soft=2.75)
  v=brush(base,src,rect,mask,tint=[114.,106.,98.],tender=True,seed=n,rich=1.)
  sheet.stamp('Wisp',rect,v,n)
def rising(sheet,n,src,base):
 if n!=331:return
 # Long wet crest and broken lower strands. The contour follows a
 # clockwise gesture, in active pixels with a vertical origin of 256.
 rect=(925,356,1195,560)
 x,y=field(rect)
 gate=stroke(rect,
  'M990 374 C1051 375 1154 396 1159 439 Q1162 465 1111 507 L1069 573 940 568 Q992 515 1006 462 Q1020 415 990 374Z',
  'M1109 461 L1191 446 1185 458 1135 481Z',soft=2.62)
 # Fitted from the dark core where it crosses clean snow. Retain the
 # direction of the finest dry strands at the turn before the snowbank.
 screen=intensity(base[slice0(rect)]);read=intensity(src[slice0(rect)])
 mid=x-1063.-.31*(y-411.)+.0045*(y-411.)**2
 pressure=fade(abs(mid),54.,21.)*fade(y,495.,388.)
 grain0=grain(rect,331)
 col=U([19.,14.,11.])+pressure[:,:,None]*U([26.,24.,22.])+grain0[:,:,None]*5.75
 delta=screen-read
 diffuse=fade(delta,3.,18.)
 a=unit(delta/np.maximum(screen-intensity(col),30.))*diffuse
 a*=gate*unit(1.015+grain0*.026)
 # Suppress broad dark values coming from the displaced rock boundary.
 coarse=blur(read,3.3)
 contrast=fade(coarse-read,-5.,21.)
 edge=fade(y,477.,511.)*fade(x,957.,1090.)
 a*=1.-edge*(1.-contrast)*.84
 a*=1.-fade(x,1114.,1141.)*fade(y,456.,475.)
 # Separate wet body and fine crumbling ends. Front-to-back alpha
 # partition leaves all strands editable without duplicating a stroke.
 head=fade(y,485.,426.)*fade(abs(mid),77.,36.)
 wet=a*head
 tips=unit((a-wet)/np.maximum(1.-wet,.0001))
 sheet.stamp('ArcCrest',rect,pigment(col,wet),n,category='foreground')
 sheet.stamp('ArcStrands',rect,pigment(col,tips),n,category='foreground')
 # Hairline threads of paper visible between bristles near the base.
 chalk=fade(y,442.,500.)*fade(x,1170.,1100.)
 chalk*=np.maximum(fade(read-coarse,4.,32.),.52*fade(read,177.,219.))
 chalk*=gate*fade(x,939.,993.)
 z=brush(base,src,rect,chalk,tint=(224.,224.,221.),chalk=True,tender=True,seed=332,rich=.93)
 sheet.stamp('ArcPaper',rect,z,n,category='foreground')
def west(sheet,n,v):
 base=sheet.render(n,render(n))
 air(sheet,n,v,base)
 rising(sheet,n,v,base)
def test():
 p=Sheet('temp');lift(p)
 rows=[];sides=[]
 for n,v in grab(POSES):
  west(p,n,v)
  raw=render(n,False);base=render(n);fresh=p.render(n,base)
  if n==331:
   r=(929,348,1188,560)
   tile=[x[slice0(r)] for x in (v,raw,fresh)]
   jpeg('centre',np.hstack(tile))
   print(n,'arc MAE',*[round(cv.absdiff(tile[0],q).mean(),3) for q in tile[1:]])
  r=(0,105,140,560)
  if n in [316,321,327,337,340,343,346,349]:
   tile=[x[slice0(r)] for x in (v,raw,fresh)]
   a=np.hstack(tile);cv.putText(a,str(n),(7,20),0,.41,(50,107,185),1)
   print(n,'left',*[round(cv.absdiff(tile[0],q).mean(),3) for q in tile[1:]])
   rows.append(a)
   if len(rows)==4:
    jpeg('west'+str(n),np.vstack([np.hstack(rows[k:k+2]) for k in [0,2]]));rows=[]
if __name__=='__main__':test()
