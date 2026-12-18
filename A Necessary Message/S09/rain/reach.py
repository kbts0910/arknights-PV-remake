"""The first hand turns through the open cuff. The four folded fingers,
index, back of the glove, sleeve, buckle and reflected light move separately.
"""
from brush import *
FADE=[(3285,1.),(3324,1.),(3325,.92),(3326,.77),(3327,.605),(3328,.451),(3329,.294),(3330,.168),(3331,.081),(3332,.021),(3333,.0)]
HEM=(3285,3286,3287,3288,3289,3290,3291,3292,3293,3294,3295,3297,3298,3299,3300,3301,3302,3304,3306,3308,3310,3312,3314,3316,3318,3319,3322,3324)
BENT=(3289,3290,3291,3292,3293,3294,3295,3297,3298,3299,3300,3301,3302)
REACH=(3304,3306,3307,3308,3309,3310,3311,3312,3313,3314,3315,3316,3317,3318,3319,3320,3322,3323,3324)
SHOULDER=(3298,3300,3301,3302,3303,3304,3305,3306,3307,3308,3309,3310,3311,3312,3313,3314,3315,3316,3317,3318,3319,3320,3322,3323,3324)
COLD=SHOULDER+tuple(range(3325,3332))
BRACE=(3285,3287,3289,3291,3293,3295,3297,3298,3299,3301,3302,3303,3305,3307,3309,3311,3313,3315,3317,3319,3320,3322,3324)
def edge_tint(n,q,a):
 if n>=3320:
  # Mouth of the cuff enters the other hand's glow.
  q[:]=u8(U(q)*U([1.003,.998,.991]))
 return q,a
def paint_sleeve(e,p):
 # The narrow silver lower rim has a separate pivot from the rotating upper cuff.
 hem_pose=attached('A','rim',[(3285,-119,-80),(3286,-94,-62),(3287,-78,-50),(3288,-66,-37),(3289,-54,-29),(3290,-47,-23),(3291,-41,-15),(3292,-34,-8),(3293,-32,0),(3294,-27,7),(3295,-25,14),(3297,-11,-7),(3298,-6,-2),(3299,0,0),(3333,0,0)])
 hem_rect=(193,210,928,955)
 paths=['M276 394 Q512 257 691 296 L842 340 C866 409 879 458 870 536 L888 619 Q847 749 831 794 L819 789 812 839 767 804 724 839 691 835 689 878 Q531 793 364 666 Q317 545 276 394 Z']
 # A broad feather is confined to the dark side of the fabric.
 m=boundary(hem_rect,*paths,feather=4.1)
 x,y=rectmap(hem_rect)
 m*=fade(x,256.,516.)*fade(y,265.,340.)
 cut(e,p,'Sleeve.Rim',hem_rect,m,hem_pose,HEM,2.41,3285,3333,FADE,'sleeve',depth=6,retouch=edge_tint,sharpen=.095)
 pivot=attached('A','mount',[(3285,-97,16),(3286,-76,33),(3288,-54,54),(3292,-30,89),(3295,-15,101),(3297,-7,23),(3299,0.,0.),(3333,0.,0.)])
 ferrule=(581,94,972,540)
 raised=['M640 182 Q756 133 860 153 L921 205 Q931 312 937 437 L897 471 745 447 638 376 Q677 279 640 182Z']
 x,y=rectmap(ferrule)
 m=boundary(ferrule,*raised,feather=4.9)
 m*=fade(x,628.,726.)*fade(y,479.,408.)
 cut(e,p,'Sleeve.Bracelet',ferrule,m,pivot,BRACE,3.88,3285,3333,FADE,'ferrule',depth=6,sharpen=.115)
 # Separate lapel and backlit forearm. Their specular tracks move in opposite directions.
 shoulder=attached('A',None,[(3298,165,28),(3301,137,16),(3303,107,7),(3304,75,3),(3305,49,0),(3307,31,-1),(3309,18,-1),(3312,9,-1),(3315,3,0),(3319,0,0),(3320,-2,4),(3322,-5,15),(3323,-5,18),(3324,-7,21),(3328,-18,29),(3333,-28,28)])
 region=(18,54,752,491)
 spec=['M64 127 L270 100 Q438 130 524 173 L554 274 Q632 325 663 379 L474 428 C329 409 189 343 69 313Z']
 x,y=rectmap(region)
 face=boundary(region,*spec,feather=13.8)
 face*=fade(x,47.,109.)*fade(x,603.,467.)
 cut(e,p,'Sleeve.Torch',region,face,shoulder,COLD,3.24,3298,3333,[(3298,1.),(3331,1.),(3333,0.)],'sleeve_light',depth=8,sharpen=.12)
 lapel=attached('A','mount')
 region=(217,53,954,477);x,y=rectmap(region)
 spec=['M240 153 Q515 112 830 133 L910 217 Q849 394 661 396 L404 404 C370 304 305 267 240 153 Z']
 m=boundary(region,*spec,feather=7.8)
 m*=fade(x,366.,479.)*fade(x,919.,825.)*fade(y,425.,371.)
 cut(e,p,'Sleeve.Lapel',region,m,lapel,SHOULDER,3.29,3298,3333,FADE,'lapel',depth=7,sharpen=.18)
def paint_bent(e,p):
 pivot=attached('A','mount',[(3289,-54,73),(3291,-40,91),(3292,-34,95),(3294,-24,101),(3295,-15,104),(3297,-3,18),(3298,-1,5),(3299,0,0),(3300,4,-1),(3301,8,1),(3302,13,3),(3303,20,4),(3305,32,7)])
 frame=(787,191,1202,614)
 curl=['M829 361 Q857 341 912 353 L1005 315 1051 361 Q1072 383 1057 447 Q1044 489 998 531 Q982 544 959 524 L874 519 Q832 457 829 361Z']
 index=['M794 202 Q892 213 1022 279 L1118 372 Q1160 429 1131 475 L1063 488 Q1052 389 1013 381 Q951 354 904 387 L809 399 Z']
 x,y=rectmap(frame)
 mask=boundary(frame,*curl,feather=4.2)
 mask*=fade(x,818.,869.)
 upper=boundary(frame,*index,feather=3.75)*fade(x,798.,848.)
 cut(e,p,'Crook.Curl',frame,mask,pivot,BENT,3.02,3289,3304,[(3289,1.),(3302,1.),(3304,.0)],'finger',depth=4,sharpen=.19)
 cut(e,p,'Crook.Index',frame,upper,pivot,BENT,3.16,3289,3304,[(3289,1.),(3302,1.),(3304,.0)],'finger',depth=4,sharpen=.18)
def paint_reach(e,p):
 pivot=attached('A','mount',[(3302,-41,-20),(3305,-36,-17),(3308,-29,-13),(3310,-17,-6),(3313,-6,3),(3315,-2,5),(3318,0,2),(3319,0,0),(3322,0,-7),(3324,-1,-12),(3329,-7,-19),(3333,-8,-21)])
 frame=(797,205,1232,643)
 index=['M834 237 Q864 274 943 310 L1174 394 Q1188 426 1132 450 L995 423 Q898 419 842 463Z']
 palm=['M829 294 Q904 267 999 358 L1083 410 Q1144 454 1164 557 Q1149 586 1090 545 L1071 572 Q998 545 1009 466 Q946 493 916 479 L829 411Z']
 x,y=rectmap(frame)
 mask=boundary(frame,*palm,feather=5.)*fade(x,834.,890.)
 m=boundary(frame,*index,feather=4.1)*fade(x,858.,895.)
 # During the occlusion the printed letters pass in front of the still opening hand.
 opacity=[(3302,0.),(3304,1.)]+FADE[1:]
 cut(e,p,'Reach.Fan',frame,mask,pivot,REACH,3.01,3302,3333,opacity,'finger',depth=8,sharpen=.175)
 cut(e,p,'Reach.Pointer',frame,m,pivot,REACH,3.15,3302,3333,opacity,'finger',depth=8,sharpen=.165)
def main():
 e=Easel(sorted(set(HEM+BRACE+BENT+REACH+COLD)))
 p=Plan()
 paint_bent(e,p);paint_reach(e,p);print('fingers',flush=True)
 paint_sleeve(e,p);p.finish('reach')
if __name__=='__main__':main()
