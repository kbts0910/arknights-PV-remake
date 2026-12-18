"""Copper sword, thorn scrolls and stippled contours in front of the title.
Coordinates are the original camera lattice. The adjustable vector paths follow
the measured grip and independent lower hooks. Surface tint is sampled only
from the core of the blade. Pressure represents ink coverage, not scene RGB.
"""
from engrave import *
from scipy.ndimage import median_filter, gaussian_filter1d
RECT=(704,0,1208,1080)
CAP='M940 65 Q929 55 950 45 Q976 52 961 68 L965 228 L934 228Z'
CROSS='M812 263 C836 251 874 247 923 223 Q949 213 967 223 Q1010 229 1066 255 Q1062 273 1042 267 L986 252 Q983 281 973 310 L930 313 923 263 Q874 241 812 277Z'
COLUMN='M929 243 L978 245 L980 388 976 565 975 737 975 806 961 988 957 1014 945 1016 935 881 931 721 928 535Z'
BRANCHES=[
 ('Scabbard',[(17,['M950 361 C858 378 889 483 858 526 Q835 564 791 541','M951 391 Q873 405 890 503 Q882 544 851 563','M903 436 C878 508 920 542 949 563']),
 (18,['M966 432 C1025 422 1054 440 1087 508','M953 434 Q1014 420 1029 517 Q1037 563 1021 564']),
 (32,['M879 489 Q870 531 886 535 L909 535','M995 492 Q994 525 1017 544'])]),
 ('Leaves',[(19,['M942 553 C935 652 773 568 783 702','M949 576 Q942 624 841 645 Q775 657 795 714',
 'M956 592 C1020 544 988 666 1060 649 Q1092 636 1093 552',
 'M965 697 C1022 673 981 583 1032 571 Q1050 566 1057 536']),
 (24,['M847 618 Q899 625 953 596','M1009 622 Q1047 659 1090 620','M1076 657 L1008 736'])]),
 ('Hook',[(18,['M947 712 Q981 713 989 728 Q997 752 977 762','M941 733 C818 796 919 911 848 961 Q833 1015 795 1002',
 'M947 748 C898 746 868 871 908 898','M956 941 Q951 988 951 1002 Q942 1036 907 1018',
 'M957 916 Q998 930 1005 966 Q1021 1036 983 1100',
 'M976 923 Q1007 930 1022 986 Q1023 1032 1012 1068',
 'M951 988 Q875 983 884 918 Q886 881 953 895',
 'M972 870 Q1019 914 1045 905 Q1045 840 1094 866',
 'M1031 882 Q1023 969 1114 980']),
 (23,['M971 924 Q997 888 1038 920','M908 1023 L920 1045'])])]
def travel(n):
 shots=np.arange(4502,4521)
 # During the fast cut the pommel is briefly hidden by the previous
 # layer. Register the shoulder with the lower two high-contrast taps.
 dx=(0,4,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,3,1)
 grip=(0,5,8,10,15,19,24,26,29,32,34,38,41,48,50,50,52,64,110)
 stem=(0,7,9,11,12,12,13,13,14,15,16,18,20,22,25,25,35,47,76)
 hook=(0,6,8,9,9,8,8,8,8,8,9,9,10,11,13,13,22,32,68)
 return [float(np.interp(n,shots,row)) for row in [dx,grip,stem,hook]]
@lru_cache(1)
def guides():
 parts=[shape(s,where=RECT[:2],size=wh(RECT),feather=1.) for s in (CAP,CROSS,COLUMN)]
 for name,paths in BRANCHES:parts.append(silhouettes(paths,RECT,2.))
 return np.array(parts)
def field(n):
 x,y=rectmap(RECT)
 dx,grip,stem,hook=travel(n)
 shift=np.interp(y,[70.,706.,980.],[grip,stem,hook])
 return U(x-dx),U(y-shift)
def masks(n):
 x,y=field(n)
 cards=guides()
 parts=np.array([cv.remap(p,x-RECT[0],y,cv.INTER_LINEAR) for p in cards])
 base=np.max(parts,axis=0)
 spread=blur(cv.dilate(base,None,iterations=22),2.)
 narrow=band(x,935.,968.,9.)*band(y,44.,224.,6.)
 wide=band(x,779.,1135.,13.)*band(y,202.,1080.,18.)
 support=np.maximum(narrow,wide*spread)
 return x,y,parts,clip(support)
def alloy(n,img):
 # Use the blade only, avoiding the transparent holes along both sides.
 # A vertical curve preserves the sunset reflected in the metal.
 dx=travel(n)[0]
 u=int(950+dx-RECT[0])
 strip=U(img[:,u-2:u+7])
 tint=median_filter(np.median(strip,axis=1),size=(21,1),mode='nearest')
 tint=gaussian_filter1d(tint,6.,axis=0)
 tint[:150]=np.minimum(tint[:150],U([70.,59.,53.]))
 tint[:150]=np.maximum(tint[:150],U([53.,43.,36.]))
 tint[150:338]=np.minimum(tint[150:338],U([74.,69.,77.]))
 tint[338:]=np.minimum(tint[338:],U([85.,104.,144.]))
 tint[338:]=np.maximum(tint[338:],U([46.,45.,60.]))
 # A few stipple holes cross the end of the shaft. Carry the ink
 # colour of its lower knot through to the tip rather than sampling paper.
 floor=int(961.+travel(n)[3])
 tint[floor:]=np.median(tint[floor-54:floor],axis=0)
 return U(tint[:,None,:])
def repair(n,p,shape,base,src):
 x,y,parts,support=shape
 col=alloy(n,src)
 ink,d=density(base,src,col)
 # Settle on the painting's own colour where contrast is high. Else
 # follow the stem's outline. A separate pressure field keeps the cutouts
 # and broken halftone triangles completely clear of the background.
 delta=U(src)-U(base)
 err=np.mean(abs(delta-(col-U(base))*ink[:,:,None]),axis=2)
 affinity=fade(err,29.,6.)
 near=fade(np.mean(abs(U(src)-col),axis=2),29.,5.)
 core=fade(np.max(parts,axis=0),.12,.95)
 weight=fade(d,9.,42.)
 positive=fade(np.mean(abs(delta),2),3.,18.)
 pressure=clip(ink*(.17+.83*np.maximum(affinity,near))*fade(ink,.03,.16))
 ideal=fade(abs(x-949.),12.,5.)*band(y,51.,1004.,12.)
 guide=near*core*.83
 guess=np.maximum(ideal*.91,guide)
 pressure=np.maximum(guess*(1.-weight),pressure*(.49+.51*np.maximum(positive,core)))
 pressure=clip(pressure*support)
 # Preserve a faint bright grain in the shaft and let its illumination
 # vary horizontally through 13 coarse colour samples.
 dense=fade(pressure,.72,.98)*near*fade(d,23.,69.)
 mat=palette(src,dense,col.mean((0,1)),(13,44),[49.,42.,37.],[100.,115.,162.])
 tint=col+np.clip(mat-col,-12.,12.)*.62
 ink,d=density(base,src,tint)
 trusted=fade(d,12.,55.)
 pressure=clip(pressure+(ink-pressure)*trusted*fade(pressure,.017,.28)*.65)
 groups=['Pommel','Guard','Sword','Scabbard','Leaves','Hook']
 spreads=np.array([cv.dilate(h,None,iterations=6) for h in parts])
 rank=(spreads+parts*.39)*U([1.05,1.04,1.01,.99,.96,.95])[:,None,None]
 no=np.max(rank,axis=0)<.01
 pick=rank.argmax(axis=0)
 pick[no&(y>197)]=1
 pick[no&(y>332)]=3
 pick[no&(y>558)]=4
 pick[no&(y>706)]=5
 for i,k in enumerate(groups):
  alpha=pressure*U(pick==i)
  mark(p,'C.Spire.'+k,n,19.1+.008*i,RECT,tint,alpha,'sword')
 return u8(base+(tint-U(base))*pressure[:,:,None]),pressure
def make():
 sc=scene(['wide','air','wind','chorus_5'])
 p=Plan();stats=[]
 for n,v in grab(range(4502,4518)):
  stage=sc.render(n)
  z=stage[box(RECT)];src=v[box(RECT)]
  after,alpha=repair(n,p,masks(n),z,src)
  err=cv.absdiff(after,src)
  if n in (4502,4503,4507,4512,4517):
   dump('testgrip'+str(n),np.hstack([src,after,u8(U(err)*3.6)]))
   dump('unitgrip'+str(n),u8(alpha*255.))
  print(n,'central before/after',round(cv.absdiff(z,src).mean(),3),round(err.mean(),3),flush=True)
 p.finish('spine')
if __name__=='__main__':make()
