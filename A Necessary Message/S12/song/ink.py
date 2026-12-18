"""Orange and silver impressions of the two lines of type.

The scaffold carries each word separately. Coverage, edge bleed and pigment
grade are measured independently; no photographed RGB patch enters a title.
"""
from ornament import *
FLASH=(4503,4505)
def sequence(n):
 if n<4470:return (0,199,W,858 if n>=4442 else 512)
 return (0,232,W,865)
def limits(n):
 knots=(4417,4418,4420,4421,4422,4423,4424,4425,4426,4427,4428,4429,4430,4431,4433,4438,4441,4443,4445,4450,4469)
 l=(0.,43.,0.,69.,34.,172.,205.,225.,239.,246.,251.,251.,254.,256.,260.,280.,306.,380.,396.,405.,431.)
 r=(136.,299.,1081.,1008.,1293.,1231.,1320.,1233.,1275.,1901.,1830.,1815.,1726.,1671.,1629.,1584.,1559.,1551.,1547.,1540.,1521.)
 t=(257,256,256,254,254,254,254,254,254,254,254,255,257,257,259,267,284,315,318,326,333)
 b=(458,458,458,459,459,459,459,459,459,459,459,459,459,459,460,466,482,489,489,490,491)
 group=(74.,186.,587.,644.,634.,603.,605.,588.,585.,576.,583.,576.,573.,575.,577.,582.,578.,573.,572.,572.,571.)
 return [float(np.interp(freeze(n),knots,a)) for a in [l,t,r,b,group]]
def places(n,rect):
 x,y=rectmap(rect)
 if n<4470:
  l,t,r,b,unused=limits(n)
  shape=band(x,l,r,13.)*band(y,t,b,12.)
  if n in (4420,4421,4422,4423,4424,4425):
   left={4420:319,4421:472,4422:500,4423:534,4424:553,4425:550}[n]
   right={4420:920,4421:682,4422:632,4423:616,4424:604,4425:595}[n]
   shape*=1.-band(x,left+8,right-5,6.)
  if n>=4442:
   low=np.interp(freeze(n),(4442,4443,4445,4449,4458,4469),(499.,573.,604.,629.,630.,629.))
   high=np.interp(freeze(n),(4442,4443,4445,4449,4458,4469),(1553.,1414.,1383.,1367.,1352.,1346.))
   bot=np.interp(freeze(n),(4442,4443,4445,4449,4458,4469),(834.,834.,824.,819.,806.,804.))
   shape=np.maximum(shape,band(x,low,high,9.)*band(y,483.,bot,11.))
  return shape
 # Second title breathes in around a point just above the centre line.
 anchors=(4470,4471,4472,4474,4480,4490,4502,4517)
 left=float(np.interp(freeze(n),anchors,(0.,45.,111.,128.,159.,183.,199.,229.)))
 right=1920.-left
 top=np.interp(freeze(n),anchors,(253.,284.,291.,305.,315.,321.,334.,344.))
 bottom=np.interp(freeze(n),anchors,(830.,792.,778.,762.,755.,750.,748.,760.))
 w=band(x,left,right,30.)*band(y,top+42.,602.,27.)
 stroke=band(y,top,522.,26.)*band(x,1101.,1358.,42.)
 below=band(y,523.,bottom,32.)*band(x,495.+.48*left,1447.-.48*left,45.)
 return np.maximum.reduce([w,stroke,below])
def principal(n,q,zone):
 b,g,r=cv.split(q)
 mask=(cv.subtract(r,b)>130)&(r>210)&(g>87)&(g<161)&(b<105)&(b>47)&(zone>.31)&(cv.subtract(g,b)>19)
 m=cv.erode(np.uint8(mask),None,iterations=2)
 pts=q[m>0]
 early=(4417,4418,4420,4422,4424,4429,4436,4442,4446,4451,4469,4470,4480,4499,4517)
 line=([79,85,86,80,74,73,74,73,71,71,71,74,76,77,79],
 [126,132,134,128,118,114,118,115,108,110,110,121,128,132,140],
 [230,239,240,239,238,237,238,237,234,235,236,238,240,241,242])
 hint=U([np.interp(freeze(n),early,h) for h in line])
 if len(pts)>49:
  average=np.median(pts,axis=0)
  hint=U(hint+np.clip(average-hint,-3.,3.)*.84)
 # Vary the palette only over broad, opaque regions of the print.
 return palette(q,m,hint,(40,13),hint-U([5.,8.,5.]),hint+U([5.,8.,5.]))
def amber(n,under,src,rect):
 base=U(under)
 q=U(src)
 zone=places(n,rect)
 pigment=principal(n,src,zone)
 b,g,r=cv.split(q)
 delta=q-base
 def project(p):
  d=p-base
  return clip(np.sum(d*delta,axis=2)/np.maximum(190.,np.sum(d*d,axis=2)))
 a=project(pigment)
 # The upper title is a graded print. The last lettering adds a wider
 # golden edge which follows the broken brush tips and their splashes.
 broad=n>=4470
 rim=clip(blur(a*(1.-a),2.3)*4.)
 pigment+=rim[:,:,None]*U([.2,15.8,6.] if broad else [1.,7.,3.8])
 if broad:
  axis=U([-.17,1.,.23])
  p=pigment-base
  axis=axis-np.sum(axis*p,axis=2)[:,:,None]*p/np.maximum(np.sum(p*p,axis=2),160.)[:,:,None]
  div=np.maximum(.18,np.sum(axis*axis,axis=2))
  field=np.sum(axis*delta,axis=2)/div
  visible=fade(a,.06,.38)*fade(r-b,35.,101.)
  wet=blur(field*visible,1.55)/(blur(a*visible,1.55)+.043)
  pigment+=np.clip(wet,-8.,34.)[:,:,None]*U([-.15,1.,.24])
 cov=project(pigment)
 # Isolated reflections on the orange book have little directional
 # change relative to the stock, so do not count as typeset characters.
 B,G,R=cv.split(delta)
 warm=fade(r-b,22.,78.)*fade(r-g,8.,40.)
 proof=np.maximum(fade(R-B,5.,34.),fade(np.mean(abs(delta),axis=2),5.,39.))
 quality=np.mean(abs(delta-(pigment-base)*cov[:,:,None]),axis=2)
 consistent=fade(quality,43.,14.)
 edge=fade(a,.017,.19)
 allow=np.maximum(fade(r,113.,193.)*warm,fade(R-B,10.,60.)*fade(r,78.,120.))
 strength=np.maximum(consistent,fade(r-b,115.,153.))
 gate=allow*(.48+.52*strength)*(.21+.79*proof)
 # Reject isolated warm material with almost no contrast against orange.
 contrast=U(np.mean(abs(pigment-base),axis=2))
 gate*=np.maximum(fade(contrast,13.,51.),fade(quality,17.,4.)*proof)
 first=clip(cov*gate)
 core=fade(first,.25,.64)
 support=cv.dilate(core,None,iterations=7 if broad else 4)
 support=blur(support,1.7)
 # Extremely faint ink around fine strokes still needs the measured
 # pressure. Avoid losing the leftmost F on the first exposure.
 amount=clip(cov*(gate+(.97-gate)*support*.85*allow))
 amount*=np.maximum(.88*fade(first,.14,.56),support)
 amount*=fade(amount,.018,.093)*zone
 return pigment,amount
def silver_flash(n,under,src,rect,prior):
 color=U([246.,247.,251.])
 strength=contour(prior,17,2.)
 a=print_ink(under,src,prior,strength,True,color,pre=.11)
 a*=np.maximum(fade(U(gray(src)),126.,237.),fade(prior,.012,.43))
 return color,a*places(n,rect)
def printwords(p,n,rect,col,a):
 x,y=rectmap(rect)
 if n<4470:
  # The third character of FOR enters separately before SHE and WILL.
  q=(4417,4420,4421,4422,4423,4424,4425,4426,4427,4428,4430,4433,4439,4442,4469)
  w0=np.interp(freeze(n),q,(300.,1110.,1068.,1030.,928.,900.,885.,687.,674.,666.,692.,692.,708.,739.,759.))
  w1=np.interp(freeze(n),q,(1220.,1231.,1242.,1290.,1324.,1337.,1332.,1269.,1193.,1167.,1164.,1156.,1150.,1124.,1104.))
  split=485. if n<4442 else 482.
  under=(y>=split)&(n>=4442)
  layout=[('FOR',(x<w0)&(~under)),('SHE',(x>=w0)&(x<w1)&(~under)),('WILL',(x>=w1)&(~under)),('SING',under)]
 else:
  split=554.+.12*np.abs(x-958.)*.22
  lower=(y>=split)&(x>499.)&(x<1448.)
  layout=[('TOMORROW',~lower),('SONG',lower)]
 for i,(tag,mask) in enumerate(layout):
  mark(p,'C.Chorus.'+tag,n,18.05+.08*i,rect,col,a*mask,'title')
def layer_over(image,rect,col,a):
 dst=image[box(rect)]
 dst[:]=u8(U(dst)+(col-U(dst))*a[:,:,None])
