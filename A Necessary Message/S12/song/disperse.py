"""Three sheets of scattering charcoal at the end of the wide shot.

The previous outlines are used as local exposure guides, while the dark
pigment changes to copper at a different rate in each vertical band.
"""
from spine import *
BOX=(0,0,W,H)
def stock(n):
 vals=np.array([[69.,57.,49.],[67.,57.,50.],[68.,57.,50.],[71.,63.,59.],
    [73.,78.,94.],[74.,85.,111.],[74.,88.,118.],[69.,83.,112.],
    [66.,76.,100.],[65.,69.,83.],[71.,73.,87.],[76.,87.,112.],
    [81.,97.,129.],[89.,108.,143.],[94.,112.,149.]])
 levels=[0.,77.,165.,251.,315.,357.,458.,577.,609.,667.,715.,793.,860.,957.,1040.]
 band=np.arange(H)
 col=U(np.stack([np.interp(band,levels,c) for c in vals.T],axis=1))
 col[669:830]-=(n-4518)*np.array([.9,1.8,2.8])
 return col[:,None,:]
def zones(n):
 x,y=screen()
 # A different lift for the handle and for the distant point.
 dy=[-1.,15.,49.][n-4518]
 bx=band(x,220.,1690.,82.)
 by=band(y,369.+dy,591.+dy,61.)
 middle=bx*by
 foot=band(x,600.,1370.,90.)*band(y,551.+dy,765.+dy,61.)
 arm=band(x,897.,1010.,29.)*band(y,85.+1.65*dy,331.+dy,15.)
 thread=band(x,746.,1153.,38.)*band(y,333.+dy,1080.+dy,52.)
 edge=np.zeros((H,W),U)
 for q in (1,-1):
  side(edge,q)[box(AREA)]=blur(cv.dilate(mask_vine(4517)[0],None,iterations=46),8.)
 growth=warp(edge,move(0.,dy),SIZE)
 reach=fade(growth,.003,.043)
 held=np.maximum.reduce([middle,foot,arm,thread,reach])
 # Assign disjoint groups so the compositing order can be changed.
 category=np.zeros((H,W),np.uint8)
 category[(x<588)&(reach>.18)]=1
 category[(x>1285)&(reach>.18)]=2
 category[(y>581.+dy)&(category==0)]=3
 category[(thread>.1)|(arm>.1)]=4
 return held,category
def grade(v,base,p0,support):
 # The paint is a low-resolution field of pigment at the dark end
 # of the predicted transmission axis. Fit two colour iterations using
 # only samples that show a dense application of charcoal.
 q=U(v);a=U(base)
 p=p0
 for j in range(2):
  alpha,contrast=density(a,q,p)
  delta=q-a
  err=np.mean(abs(delta-(p-a)*alpha[:,:,None]),axis=2)
  wt=support*fade(alpha,.62,.97)*fade(contrast,12.,47.)*fade(err,38.,10.)
  wt*=fade(np.mean(abs(q-p),axis=2),51.,18.)
  shape=(24,24)
  den=blur(area(wt,shape),.69)
  # Integrate the slowly changing pigment separately from pressure.
  offset=blur(area(wt[:,:,None]*(delta-(p-a)*alpha[:,:,None]),shape),.69)
  correction=up(offset/(den+.012)[:,:,None])
  p=U(p0)+np.clip(p-p0+correction,-29.,33.)
 return p
def dispersed(n,base,v):
 full,category=zones(n)
 tint=grade(v,base,stock(n),full)
 a,d=density(base,v,tint)
 colour=U(v);other=U(base)
 diff=colour-other
 score=np.mean(abs(diff-(tint-other)*a[:,:,None]),axis=2)
 similar=fade(score,35.,7.)
 middle=fade(np.mean(abs(colour-tint),axis=2),39.,8.)
 global_change=fade(np.mean(abs(diff),axis=2),2.3,12.)
 src=a*(.21+.79*np.maximum(middle,similar))
 reliable=fade(d,4.,28.)
 local=cv.GaussianBlur(a*similar*reliable,(11,11),2.)
 guide=fade(local,.22,.71)*middle
 full=clip(full)
 weight=np.maximum(reliable,.38)
 core=clip(src*weight+guide*(1.-weight))
 gate=fade(a,.037,.185)
 core*=np.maximum(gate,guide)*np.maximum(global_change,.46+.45*middle)
 # Loose single pigment grains outside the registered silhouettes.
 dark=U(gray(base))-gray(v)
 pepper=dark-cv.GaussianBlur(dark,(7,7),1.31)
 grit=fade(pepper,8.,26.)*fade(dark,6.,23.)*similar*fade(d,24.,85.)
 sheet=clip(core*full)
 grains=clip(src*grit*(1.-full))
 return tint,sheet,grains,category
def paint0(n,p,z,v):
 tint,ink,grit,group=dispersed(n,z,v)
 for j,tag in enumerate(['Across','West','East','Words','Grip']):
  alpha=ink*U(group==j)
  mark(p,'C.Scatter.'+tag,n,19.38+.024*j,BOX,tint,alpha,'dissolve')
 mark(p,'C.Scatter.Grains',n,19.55,BOX,tint,grit,'dust')
 a=clip(ink+grit)
 q=u8(U(z)+(tint-U(z))*a[:,:,None])
 diff=cv.absdiff(q,v)
 dump('carbon'+str(n),np.vstack([block(r,n,1104) for r in (v,q)]))
 dump('soot'+str(n),u8(a*255.))
 dump('bister'+str(n),u8(U(diff)*3.8))
 print(n,'error',round(cv.absdiff(z,v).mean(),3),round(diff.mean(),3),'grit',round(float(grit.mean()),6),flush=True)
def make():
 sc=scene(['wide','air','wind'])
 p=Plan()
 for n,v in grab([4518,4519,4520]):paint0(n,p,sc.render(n),v)
 p.finish('disperse')
if __name__=='__main__':make()
