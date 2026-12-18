"""Registration of the overlapping paintings, in the space of each gesture."""
from camera import *
from inkmask import *
SECTORS={
 'A':{'rim':(580,550,900,900),'finger':(854,244,1210,619),'mount':(590,164,925,314),'glow':(132,159,575,395)},
 'B':{'back':(806,139,1189,385),'thumb':(994,578,1125,819),'palm':(807,459,1040,795),'right':(1040,386,1310,546),'cuff':(1287,616,1781,974),'left':(428,596,700,904)}
}
@lru_cache(None)
def rough(which):return rough_a() if which=='A' else rough_b()
def traces(k):
 mats=rough(k);hits={}
 for n in range(min(mats)+1,max(mats)+1):
  z=tacks()[n]
  p=transform(z[:,:2],inv(mats[n-1]))
  q=transform(z[:,2:4],inv(mats[n]))
  hits[n]=(p,q-p,z[:,4])
 return hits
def report(k):
 print(k,'-',' '.join('%14s'%j for j in SECTORS[k]))
 for n,(p,d,c) in traces(k).items():
  if n in HOLD:continue
  row=[]
  for name,rect in SECTORS[k].items():
   delta=d[inside(p,rect)]
   if len(delta)<2:row.append(' '*14)
   else:
    t=np.median(delta,0);row.append('%3d %4.1f %4.1f'%(len(delta),*t))
  print(n,*row)
def clean(n,v):
 v=v.copy()
 if n<3352 or n>=3357:
  # Ink is deliberately left unpainted for later coverage-aware fusion.
  pass
 m=np.zeros((H,W),np.uint8)
 m[:132]=255;m[948:]=255
 a=letterpress(n,(0,UP,W,DOWN))
 m[UP:DOWN]=cv.dilate(np.uint8(a>.093),None,iterations=1)*255
 return np.dstack([v,255-m])
def study(which):
 mats=rough(which)
 nums=[3285,3288,3290,3292,3294,3295,3297,3299,3301,3303,3305,3307,3309,3311,3313,3315,3317,3319,3322,3324,3327,3329,3331] if which=='A' else [3325,3328,3330,3331,3333,3335,3338,3340,3343,3346,3348,3350,3353,3356,3359,3363,3366,3368,3371,3373,3375,3377,3380,3383,3386,3389,3392,3395,3397,3399]
 rect=(0,0,1400,1000) if which=='A' else (150,100,1900,1100)
 l,t,r,b=rect
 for n,v in grab(nums):
  hit=clean(n,v)
  hit=warp(hit,chain(mats[n],move(l,t)),(r-l,b-t),True,cv.INTER_LINEAR)
  # Raise the viewing exposure so the dark cuff and cast shadows can be traced.
  q=hit[:,:,:3].copy()
  q=u8(255.*np.maximum((q.astype(U)-7.)/248.,0.)**.59)
  q[hit[:,:,3]<216]=[22,17,21]
  grid(q,which+str(n),rect,100,r-l)
  if n%5==0:print(which,n,flush=True)
def main():
 if len(sys.argv)>1:study(sys.argv[1])
 else:report('A');report('B')
if __name__=='__main__':main()
