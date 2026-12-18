"""Print stencils, camera-offset keyframes and motion-echo drawings on the two leading pans."""
from lead import *
LEVEL={
 'Hilt':dict(Rage=14.,Blade=14.8,Battles=15.,End=15.1,Meta=14.4),
 'Silk':dict(Peace=15.,Rage=15.1,Life=14.,Line=15.2,Scratch=14.2)}
@lru_cache(16)
def stamp(k,label):return die(k,label)
def keys(k,label,start,end):
 l,t,w,h=bounds_gate(k,label)
 return [key(n,l+x,t+y) for n in range(start,end+1) for x,y in [offset(k,n,label)]]
def ordinary(p,k,label,start,end,plate=None):
 tag=k+'_'+label
 asset=save(tag,paint(INK,stamp(k,label) if plate is None else plate))
 p.place(tag,asset,LEVEL[k][label],keys(k,label,start,end),plane='type')
def dimensions(k,label,n):
 x,y=offset(k,n,label)
 l,t,w,h=bounds_gate(k,label)
 if k=='Hilt':
  if label=='Rage' and n==2204:return 337,265,835,956
  if label=='Blade' and n==2204:return 781,467,1311,590
  if label=='Battles' and n==2204:return 1192,497,1539,577
  if label=='End' and n==2204:return 1756,485,1920,576
  if label=='Meta' and n==2204:return 191,621,473,937
 if k=='Silk':
  if label=='Line':
   if n<=2207:return 339,491,1002,585
   return max(563,int(l+x-115)),int(t+y-5),min(1309,int(l+w+x+68)),int(t+h+y+5)
  if label=='Peace' and n>=2257:return 211,121,494,908
  if label=='Rage' and n>=2257:return 1732,121,1920,932
 prior=31 if n<2203 or k=='Silk' else 73
 return max(0,round(l+x)-prior),max(0,round(t+y)-prior),min(1920,round(l+x+w)+prior),min(1080,round(t+y+h)+prior)
def box_pad(a,i,j,left,right,top,bottom):
 if not any([left,right,top,bottom]):return a
 w=right+left+1;h=bottom+top+1
 return cv.dilate(a,np.ones((h,w),'uint8'),anchor=(right,bottom))
def supports(k,label,n,box):
 l,t,r,b=box
 p,q,w,h=bounds_gate(k,label)
 x,y=offset(k,n,label);m=move(p+x-l,q+y-t)
 guide=warp(stamp(k,label),m,(r-l,b-t))
 n0=n-1
 if n0 in HOLD:n0-=1
 if n0<interval(k).start:x0,y0=x,y
 else:x0,y0=offset(k,n0,label)
 px=int(abs(x-x0));py=int(abs(y-y0))
 ll=rr=tt=bb=2
 if k=='Hilt':
  if n<=2155:
   if label=='Rage' and n==2147:guide=box_pad(guide,0,0,0,0,8,8)
   elif label=='Rage':
    tt=10;bb=round(py*1.28)+8
    if n in (2148,2150):tt=33;bb=176
   elif label=='Blade':tt=8;bb=min(46,py+14)
   else:tt=5;bb=11
  elif n==2204:
   if label=='Rage':ll,rr=246,12
   if label=='Blade':ll,rr=109,110
   if label=='Battles':ll,rr=37,163
   if label=='End':ll,rr=57,119
   if label=='Meta':ll,rr=77,73
  else:
   ll=round(px*1.73)+6;rr=8
   if n==2203:ll+=14
 if k=='Silk':
  if n in (2257,2258):
   if label in ('Peace','Rage'):tt=16;bb=77 if n==2257 else 146
   else:tt=7;bb=15
  elif n==2205:
   ll=rr=11
  else:
   ll=round(px*1.08)+9;rr=10
   if label=='Line' and n<=2207:ll=215;rr=117
 wide=box_pad(guide,0,0,ll,rr,tt,bb)
 return fade(wide,.033,.295),guide
@lru_cache(2)
def phases(n):
 return load('wet%d.png'%n,0),load('salt%d.png'%n,0)
def rectify_ink(k,n,label):
 box=dimensions(k,label,n);l,t,r,b=box
 wet,salt=phases(n)
 guard,guide=supports(k,label,n,box)
 soft=wet[t:b,l:r].astype(U)/255.;pure=salt[t:b,l:r].astype(U)/255.
 a=clip(.74*soft+.38*pure)
 if k=='Hilt' and label in ('Rage','Blade'):
  halo=clip((.47*soft+.65*pure-.085)/.875)
  a=np.where(soft>.56,np.maximum(a,halo),halo)
  if label=='Rage':
   if n==2147:a=clip((.35*soft+.65*pure-.092)*1.13)
   if n in (2148,2150,2151,2152):a=clip((a-.11)*1.24)
   if n>=2195:a=clip((a-.10)*1.18)
   if n==2204:
    xx=np.arange(l,r,dtype=U)
    yy=np.arange(t,b,dtype=U)[:,None]
    guard*=1.-fade(yy,631.,657.)*fade(xx,404.,353.)
  if label=='Blade' and n==2204:guard*=fade(np.arange(l,r,dtype=U),821.,881.)
 if k=='Hilt' and label=='Meta':a=clip((a-.026)*1.14)
 if k=='Hilt' and label=='End' and n==2204:a=guide*.185
 if k=='Silk' and label=='Line' and n==2206:guard*=fade(np.arange(l,r,dtype=U),999.,971.)
 if k=='Silk' and label=='Line':
  if n==2205:guard=fade(np.arange(t,b,dtype=U)[:,None],511.,525.)*fade(np.arange(t,b,dtype=U)[:,None],568.,557.)
  if n<=2207:guard=guard*fade(np.arange(l,r,dtype=U),343.,382.)
 if k=='Silk' and label=='Peace':
  guard*=fade(np.arange(l,r,dtype=U),230+offset(k,n,label)[0],246+offset(k,n,label)[0])
 a=clip((a-.028)*1.05)*guard
 return a,l,t
def effects(k,label):
 if k=='Hilt':
  if label=='Meta':return [2147,2148,2150,2151,2202,2203,2204]
  return [2147,2148,2150,2151,2152,2153,2154,2155,2195,2197,2199,2200,2201,2202,2203,2204]
 if label in ('Life','Scratch'):return []
 if label=='Line':return [2205,2206,2207,2208,2209,2210,2211,2212,2214,2216,2258]
 if label in ('Peace','Rage'):return [2205,2206,2207,2208,2209,2210,2211,2212,2255,2256,2257,2258]
 raise ValueError(label)
def stamp_track(p,k,label):
 tags=effects(k,label);start,end,_=SHOTS[k]
 if not tags:return ordinary(p,k,label,start,end)
 cut=int(np.argmax(np.diff(tags)))+1
 ordinary(p,k,label,tags[cut-1]+1,tags[cut]-1)
 for i,n in enumerate(tags):
  v,l,t=rectify_ink(k,n,label)
  name=k+'_'+label+'_Echo_'+str(n)
  asset=save(name,paint(INK,v))
  m=n if i==cut-1 or i==len(tags)-1 else tags[i+1]-1
  p.expose(name,asset,LEVEL[k][label],n,m,l,t,plane='wet')
def compose():
 p=Plan()
 for k in LEVEL:
  for label in GATES[k]:stamp_track(p,k,label)
 a=save('Silk_Hairline',paint(INK,horizontal()))
 f=[]
 for n in interval('Silk'):
  x,y=offset('Silk',n,'Line')
  f.append(key(n,50+x,532+y,1.,min(1.,(n-2204)*.18)))
 p.place('Silk_Hairline',a,14.67,f)
 # The silver vine has a warm rolloff, behind the dry white dots.
 a=stamp('Silk','Life')
 g=blur(a,4.)*.64+blur(a,11.)*.47
 glow=save('Silk_Silver_Leak',paint([167,205,249],clip(g)))
 p.place('Silk_Silver_Leak',glow,13.91,keys('Silk','Life',2205,2258),plane='emission')
 p.finish('slur')
if __name__=='__main__':compose()
