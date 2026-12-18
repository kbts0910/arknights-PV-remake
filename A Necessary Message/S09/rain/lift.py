"""Opposite gesture and shadow choreography. Units in this plate are F3356 pixels."""
from brush import *
_BACK=[(3323,0.),(3324,.028),(3325,.082),(3326,.137),(3327,.204),(3328,.294),(3329,.346),(3330,.414),(3331,.552),(3332,.746),(3333,.947),(3334,1.)]
_UPPER=[(3324,0.),(3325,.007),(3326,.037),(3327,.077),(3328,.127),(3329,.275),(3330,.502),(3331,.739),(3332,.898),(3333,1.)]
_SLEEVE=[(3324,.0),(3325,.041),(3326,.139),(3327,.232),(3328,.385),(3329,.521),(3330,.678),(3331,.841),(3332,.938),(3333,1.)]
BACK=[3333,3336,3339,3342,3346,3350,3353,3356,3359,3363,3367,3371,3376,3380,3384,3388,3392,3396,3399]
GLOVE=[3333,3336,3339,3341,3342,3343,3344,3346,3347,3348,3349,3350,3351,3352,3353,3354,3355,3356,3357,3358,3359,3360,3363,3365,3367]
FOREARM=[3325,3326,3327,3328,3329,3330,3331,3332,3333,3336,3338,3339,3340,3341,3342,3343,3344,3346,3347,3348,3349,3350,3351,3353,3355,3357,3360,3363,3366]
def upper_painting(e,p):
 # Separate the fingertips of the gripping figure from the fluted cuff.
 pose=attached('B','back')
 rect=(650,30,1368,598);x,y=rectmap(rect)
 inner='M922 189 Q944 187 970 195 Q1021 191 1052 203 Q1086 179 1107 225 L1094 294 1072 291 Q1078 341 1054 347 L1026 347 926 387 858 360 Q877 234 922 189Z'
 cuff=['M703 68 Q838 70 913 89 L1101 98 Q1167 119 1180 190 L1221 221 1213 273 C1267 294 1233 349 1210 379 Q1242 426 1183 455 L1098 498 Q1033 522 1010 514 Q970 548 937 514 L888 539 Q842 526 832 449 L775 428 737 317 Z']
 m=boundary(rect,*cuff,feather=9.)
 m*=fade(y,46.,101.)*fade(x,698.,783.)*fade(y,539.,494.)
 # Keep the two nearer reaching hands out of the high collar.
 isolation=['M1040 471 Q1057 434 1114 477 L1166 469 L1213 509 1094 579 Q1068 514 1040 471Z',
   'M1094 415 Q1085 374 1152 375 L1240 384 1240 521 1123 453Z',
   'M973 514 Q998 450 1046 486 L1037 572 929 595 932 519Z']
 m*=1.-boundary(rect,*isolation,feather=3.25)
 m*=1.-boundary(rect,inner,feather=4.)*.86
 cut(e,p,'Crest.Ruffle',rect,m,pose,BACK,5.11,3323,3399,_BACK,'ruffle',depth=9,sharpen=.13)
 zone=(801,129,1156,418)
 q=boundary(zone,inner,feather=4.3);q=blur(aura(q,9),1.95)
 cut(e,p,'Crest.Fist',zone,q,pose,BACK,5.28,3323,3399,_BACK,'upper_fingers',depth=7,sharpen=.18)
def gloved_hand(e,p):
 pose=attached('B','right',[(3366,0,0),(3374,-.55,-.10),(3383,-.90,-.57),(3399,-.70,-.91)])
 base=(1020,351,1427,750)
 index='M1091 382 C1147 364 1203 395 1228 412 L1303 463 Q1368 522 1318 565 Q1270 563 1234 518 L1185 473 Q1118 474 1115 432 L1094 423Z'
 thumb='M1037 460 Q1063 420 1114 473 L1152 517 Q1203 505 1245 483 L1307 550 1294 622 1196 675 Q1130 623 1105 548 Q1034 510 1037 460Z'
 shaft='M1170 515 Q1182 473 1240 457 Q1304 450 1342 512 Q1362 552 1369 648 L1404 685 1341 722 1229 688 Q1166 654 1142 598Z'
 # The different shadows of the index and the two fingers behind it are baked
 # into independent poses, so a light pass can be shifted by a frame.
 for spec,z,part in [(shaft,6.82,'Heel'),(thumb,6.94,'Thumb'),(index,7.02,'Index')]:
  m=boundary(base,spec,feather=3.4)
  if part=='Heel':
   x,y=rectmap(base);m*=fade(y,720.,655.)*fade(x,1405.,1347.)
  cut(e,p,'Right.'+part,base,m,pose,GLOVE,z,3324,3399,_UPPER,'right_fingers',depth=8,sharpen=.16)
def extended(e,pose,rect,frames,extras,limit=847):
 # Reconstruct only the bottom strip initially hidden by the film aperture.
 # The material above it comes from the clean, early poses before the braid.
 def append(items):
  l,t,r,b=rect
  for n in frames:
   rgb,missing=items[n]
   for q in extras:
    color,bad=q
    accept=missing&~bad
    accept[:max(0,limit-t)]=False
    rgb[accept]=color[accept];missing[accept]=False
  return items
 return append
def arm(e,p):
 pose=attached('B','cuff',[(3366,0,0),(3374,.44,-.12),(3383,3.,.85),(3388,3.,.87),(3392,2.,.12),(3399,1.,-.1)])
 rect=(1076,515,2032,1180)
 x,y=rectmap(rect)
 m=boundary(rect,'M1120 581 Q1196 524 1291 604 L1366 624 Q1555 715 1794 846 L1968 928 2040 1180 1370 1180 Q1380 924 1271 803 Q1167 699 1120 581Z',feather=9.)
 # Keep the ink inside the curved blue seam of the sleeve.
 m*=fade(x,1112.,1178.)*fade(y,568.,640.)
 extensions=[e.sample(n,pose,rect) for n in [3377,3386,3392,3399]]
 cut(e,p,'Right.Sleeve',rect,m,pose,FOREARM,6.42,3324,3399,[(3324,0.),(3325,1.)],'right_sleeve',depth=5,sharpen=.17,coverage=extended(e,pose,rect,FOREARM,extensions))
def blur3d(a):return np.stack([blur(U(q),1.1) for q in a])
def left(e,p):
 pose=attached('B','left',[(3374,0.,0.),(3382,-.13,.37),(3386,-.28,.84),(3393,-.54,.68),(3399,-.67,.25)])
 envelope=[(3350,0.),(3351,1.)]
 hand=(518,534,820,966)
 m=boundary(hand,'M553 837 Q559 756 551 687 C574 635 657 584 686 611 Q685 631 673 643 L713 654 749 669 687 702 Q697 866 620 889 L587 895Z',feather=7.5)
 x,y=rectmap(hand);m*=fade(y,906.,842.)
 stamps=[3351,3352,3353,3354,3355,3356,3358,3361,3364,3367,3371,3374,3376]
 cut(e,p,'Left.Knuckles',hand,m,pose,stamps,6.29,3350,3399,envelope,'left_fingers',depth=7,sharpen=.2)
 rect=(136,678,780,1208)
 x,y=rectmap(rect)
 shape1='M113 1004 Q472 903 553 777 L666 702 739 785 660 909 Q589 925 516 1138 L179 1197Z'
 m=boundary(rect,shape1,feather=12.)
 m*=fade(y,719.,789.)*fade(x,154.,236.)
 times=[3351,3352,3353,3354,3355,3356,3359,3362,3365]
 extras=[]
 for n in [3375,3383,3387,3392,3399]:
  color,bad=e.sample(n,pose,rect)
  # Recover the new part of the lower cuff behind the crossing black braid.
  extras.append((color,bad))
 # All these belated glimpses are partly hidden. Keep the clearest shaft
 # at each point, then suppress thin occluders along its lower edge.
 views=np.stack([img for img,_ in extras])
 vote=np.stack([np.where(bad,-1.,U(gray(img))) for img,bad in extras])
 choice=np.argmax(blur3d(vote),axis=0)
 bright=np.take_along_axis(views,choice[None,:,:,None],axis=0)[0]
 extras=[(bright,vote.max(0)<0)]
 cut(e,p,'Left.Wrist',rect,m,pose,times,6.16,3350,3399,envelope,'left_sleeve',depth=5,sharpen=.12,coverage=extended(e,pose,rect,times,extras))
def hand_mask(rect):
 blade='M813 728 Q813 682 843 660 Q854 595 896 575 Q907 534 984 509 Q1000 462 1024 488 C1048 510 1004 646 1024 697 L1033 711 Q1049 714 1053 682 Q1071 638 1104 670 Q1131 686 1086 756 L1019 844 1001 1047 838 1070 818 852Z'
 return boundary(rect,blade,feather=2.2)
def palm(e,p):
 pose=attached('B','palm',[(3324,-.5,1.3),(3333,0.,1.),(3343,0.,.3),(3347,0.,0.),(3365,0.,0.),(3379,.83,-.25),(3385,.76,.68),(3390,.65,1.1),(3399,.22,.96)])
 rect=(755,421,1164,1108);x,y=rectmap(rect)
 shape1=hand_mask(rect)
 thumb='M1013 698 L1051 663 Q1106 615 1125 701 Q1116 730 1058 807 L1024 820Z'
 m=boundary(rect,thumb,feather=4.)
 stamps=[3347,3354,3359,3363,3365]
 fingers=shape1*(1.-m*.71)
 fingers*=fade(y,1040.,952.)
 cut(e,p,'Near.Palm',rect,fingers,pose,stamps,7.65,3324,3399,_UPPER,'front_fingers',depth=4,sharpen=.19)
 cut(e,p,'Near.Thumb',rect,shape1*blur(aura(m,5),1.45),pose,stamps,7.76,3324,3399,_UPPER,'front_fingers',depth=4,sharpen=.19)
 # The exposure reaches the nearer fingers before it clears the heel.
 early=shape1*fade(x,994.,885.)*fade(x,801.,847.)*fade(y,630.,717.)*fade(y,879.,834.)
 shade_ref=save('Near.Dusk',paint([18.,15.,16.],early))
 p.place('Near.Dusk',shade_ref,7.81,[affinekey(n,chain(pose(n),move(*rect[:2])),tween(n,[(3324,.0),(3329,.52),(3332,.62),(3334,.48),(3338,.24),(3343,.06),(3347,.0)])) for n in range(3324,3348)],role='moving_shadow')
 # Lower white wedge and midnight sleeve are separate from the fingers.
 coat=attached('B')
 sky=(659,837,1030,1195)
 tri=boundary(sky,'M697 1145 Q733 1017 830 902 L900 1022 941 1166 828 1181 Z',feather=4.6)
 xx,yy=rectmap(sky)
 tri*=fade(xx,668.,744.)*fade(yy,893.,924.)
 cut(e,p,'Near.Cuff',sky,tri,coat,[3372,3377,3381,3385,3388,3391,3395,3397,3399],7.34,3352,3399,[(3352,0.),(3356,1.)],'near_cuff',depth=6,sharpen=.12)
def shade(p):
 pose=attached('B','palm');rect=(831,455,1091,763);x,y=rectmap(rect)
 hand=hand_mask(rect)
 stops=[(3365,424,258),(3366,469,280),(3367,505,304),(3368,524,313),(3369,561,324),(3371,604,371),
   (3372,612,416),(3373,630,463),(3374,641,486),(3375,651,490),(3376,661,494),
   (3377,669,497),(3378,679,500),(3379,684,505),(3380,689,508),(3382,695,511),(3384,698,513),
   (3386,694,509),(3388,689,502),(3390,678,497),(3391,674,490),(3392,666,475),
   (3393,659,462),(3395,636,436),(3396,626,422),(3397,612,412),(3398,601,399),(3399,584,383)]
 for n in samples(range(3366,3400)):
  lower,upper=tween(n,stops)
  # The penumbra is slanted: the index falls out of the light before the next finger.
  diagonal=.49*(x-994.)-.00135*(x-973.)**2
  illum=fade(y,lower+diagonal+50.,lower+diagonal-45.)
  ring=tween(n,[(3366,288.),(3371,516.),(3373,576.),(3375,564.),(3377,551.),(3379,541.),(3383,528.),(3386,516.),(3388,532.),(3391,554.),(3393,571.),(3396,594.),(3399,612.)])
  edge=upper+diagonal*.23
  edge+=(ring-edge)*fade(x,992.,954.)
  clear=fade(y,edge-20.,edge+20.)
  a=illum*clear*fade(x,892.,927.)*fade(x,1066.,1018.)*hand
  a*=fade(y,743.,708.)
  color=np.zeros((*x.shape,3),U)
  color[:]=[25.,20.,21.]
  color+=((.22-.16*fade(n,3383.,3399.))*(y-502.)/6.)[:,:,None]
  if np.max(a)<.008:continue
  label='Near.Shade_'+str(n)
  asset=save(label,paint(color,a*.986))
  p.place(label,asset,7.86,[affinekey(j,chain(pose(j),move(rect[0],rect[1]))) for j in span(n,stage(n))],role='moving_shadow')
def main(task):
 p=Plan()
 if task=='upper':
  e=Easel(BACK+GLOVE);upper_painting(e,p);gloved_hand(e,p)
 elif task=='sleeves':
  e=Easel(FOREARM+[3352,3354,3356,3358,3359,3361,3362,3364,3365,3367,3371,3374,3375,3376,3377,3383,3386,3387,3392,3399])
  arm(e,p);left(e,p)
 elif task=='palm':
  e=Easel([3347,3354,3359,3363,3365,3372,3377,3381,3385,3388,3391,3395,3397,3399]);palm(e,p);shade(p)
 else:raise ValueError(task)
 p.finish(task)
if __name__=='__main__':main(sys.argv[1])
