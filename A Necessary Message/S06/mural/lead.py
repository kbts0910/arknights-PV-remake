"""Restored small type and the illuminated crossguards. No font installation required."""
from typeproof import *
INK=[250,249,251]
def bounds_gate(k,label):
 l,t,r,b=GATES[k][label]
 return l,t,r-l,b-t
def gate(k,label):
 l,t,r,b=GATES[k][label]
 return np.meshgrid(np.arange(l,r,dtype=U),np.arange(t,b,dtype=U))
def quant(k,label):
 v=load(k+'_'+label+'_initial.png')
 return [a.astype(U)/255. for a in cv.split(v)]
def crisp(a,v=.25,r=.91):
 return clip(a+v*(a-blur(a,r)))
def die(k,label):
 low,m,high=quant(k,label)
 x,y=gate(k,label)
 z=.635*m+.165*low+.2*high
 if k=='Hilt':
  if label=='Rage':
   # Restore the fine horizontal bars protected by a 3 px opening.
   core=fade(blur(z,.66),.465,.75)
   protect=cv.dilate(core,None,iterations=2)
   thin=fade(cv.dilate(z,None,iterations=1),.6,.82)
   clean=clip((z-.082)*1.18)
   a=clean*np.maximum(protect,thin)
   meta=fade(y,643.,649.)*fade(y,673.,669.)*fade(x,306.,288.)*fade(x,259.,264.)
   a*=1.-meta
   return crisp(a,.32)
  if label=='Blade':
   blade=shape('M31 66 L34 61 69 63 97 63 104 60 112 38 116 22 123 24 119 48 119 55 166 56 205 57 258 60 318 57 370 58 425 67 385 74 328 75 264 78 206 77 122 78 117 82 118 90 125 111 118 115 111 102 102 77 95 74 52 74 32 72Z',feather=.98,size=(z.shape[1],z.shape[0]))
   return crisp(np.minimum(z,cv.dilate(blade,None,iterations=2)),.21)
  if label=='Meta':
   keep=(x<176)|((x<300)&(y>641)&(y<672))|((x>175)&(x<229)&(y>724)&(y<772))
   erase=((x>=245)&(x<263))
   z*=keep&~erase
  if label in ('Battles','End'):z*=fade(y,510.,522.)*fade(y,575.,565.)
 elif k=='Silk':
  if label=='Peace':
   z*=fade(x,244.,249.)
   z*=np.maximum.reduce([fade(abs(y-542.),1.2,3.5),fade(x,277.,257.),fade(z,.69,.93)])
  if label=='Life':
   import grain
   # Top and bottom leaves were stamped from one carved block.
   reverse=warp(z,np.array([[1.,0.,0.],[0.,-1.,602.]]),z.shape[1::-1])
   z=np.maximum(z,reverse*.705)
   z*=fade(x,250.,244.)
   z=grain.dots(clip(z*1.22),983,5.13,.59,1.13,1.22)
  if label=='Scratch':
   keep=(x<1757)|((y<365)&(x<1760))|((y>=517)&(y<553))
   z*=keep
  if label=='Rage':z*=fade(x,1750.,1758.)
  if label=='Line':z*=fade(y,509.,519.)*fade(y,569.,560.)
 elif k=='Sight':
  if label=='Blade':
   keep=(abs(x-960.)<16.)|((abs(y-787.)<34.)&(abs(x-960.)<52.))
   z*=keep
  else:raise ValueError(label)
 z=clip((z-.023)*1.09)
 return crisp(z,.41)
def phrase():
 # Repeated glyphs rescue TOMORROW'S where the white type crosses the light hair.
 _,a,_=quant('Song','Line')
 o=crisp(a,.49)
 out=np.zeros_like(o)
 xx,yy=gate('Song','Line')
 def copy(first,last,dest):
  l=first-643;r=last-643;u=dest-643
  patch=o[17:46,l:r]
  z=out[17:46,u:u+r-l]
  np.maximum(z,patch,out=z)
 copy(674,728,674)
 copy(748,790,748)
 copy(810,867,810)
 copy(748,760,889)
 copy(834,841,902)
 # The crossbars and an oval punch are separately reusable.
 copy(969,981,969)
 copy(687,712,982)
 copy(687,712,1028)
 copy(714,728,1054)
 copy(714,728,1070)
 copy(687,712,1085)
 copy(810,833,1109)
 copy(1131,1135,1131)
 copy(748,760,1137)
 copy(748,760,1170)
 copy(687,712,1183)
 # Native-size drawing on a four-times finer type grid.
 temp=np.zeros((252,2544),np.uint8)
 def ribbon(x,y,p,erase=False):
  pts=path(p)+[x-643.,y-330.]
  cv.fillPoly(temp,[np.int32(np.rint(pts*4))],0 if erase else 255,cv.LINE_AA)
 def N(x):
  ribbon(x,350,'M0 0 L3 0 12 17 12 1 10 0 15 0 13 1 13 24 12 24 2 5 2 22 4 23 0 23 1 21 1 2Z')
 def G(x):
  cv.ellipse(temp,(4*(x-643)+47,125),(46,46),0,0,360,255,3,cv.LINE_AA)
  cv.ellipse(temp,(4*(x-643)+47,125),(43,44),0,115,243,255,6,cv.LINE_AA)
  ribbon(x,350,'M20 7 L27 7 27 17 20 23 17 22 20 17Z',True)
  ribbon(x,350,'M23 0 L23 8 21 5 20 4 21 3Z')
  ribbon(x,350,'M13 11 L26 11 23 12 23 23 21 21 17 23 21 20 21 12 13 12Z')
 N(910);G(924);N(1209);G(1224)
 ribbon(1009,350,'M0 23 L1 22 6 0 11 17 15 0 21 23 16 23 18 22 14 6 10 23 9 23 5 6 2 22 4 23Z')
 np.maximum(out,area(temp,(636,63)).astype(U)/255.,out=out)
 out*=fade(yy,346.,349.)*fade(yy,377.,373.)
 return clip(out*1.08)
def horizontal():
 # Hairline connecting the two words across the silver terminal.
 w=615;h=22
 x=np.arange(w,dtype=U)
 q=10.8+.65*np.sin(x*.025)+.31*np.sin(x*.079)
 sh=dotfield(np.random.default_rng(164),(w,h),1.6)
 line=np.exp(-.5*((np.arange(h,dtype=U)[:,None]-q)/.81)**2)
 return clip(line*(.71+sh*.186))
def proof():
 for k in GATES:
  a=np.zeros((1080,1920),U)
  for label,(l,t,r,b) in GATES[k].items():
   if k in ('Song','Sight') and label=='Line':
    g=phrase();dump('serif',u8(up(g,(1272,126))*255.));continue
   z=die(k,label)
   v=a[t:b,max(l,0):r]
   np.maximum(v,z[:,max(0,-l):],out=v)
  if k in ('Hilt','Silk'):dump(k+'_dies',u8(255*a[132:948]))
if __name__=='__main__':proof()
