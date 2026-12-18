"""Collect registered pigment observations from the steady parts of each exposure."""
from mesh import *
import gc
def discard(k,n,v):
 mask=openmatte(n,v)
 lo=v.min(axis=2);hi=v.max(axis=2)
 chroma=hi-lo
 t=(k=='Song' and n<2327) or (k=='Hilt' and n>=2203)
 z=zones(k,t,SIZE)
 extra=(z>0)&(lo>154)&(chroma<13)
 if k=='Hilt':
  extra&=lo>178
  if n>=2202:
   extra[498:592,620:]=((lo>139)&(chroma<24))[498:592,620:]
  if n>=2204:
   extra[498:588,693:]=True
 elif k=='Silk':
  extra|=(z>0)&(lo>148)&(chroma<18)
  if n>=2252:extra[134:925,1670:]|=((chroma<25)&(lo>180))[134:925,1670:]
 elif k=='Sight':
  extra|=(z>0)&(lo>200)&(chroma<24)
  # Pale flash material over the coat is independent of the drawing.
  extra[653:863,1382:1698]|=(lo[653:863,1382:1698]>213)
  extra[743:948,427:802]|=(lo[743:948,427:802]>207)&(chroma[743:948,427:802]<37)
 elif k=='Song':
  extra|=(z>0)&(lo>225)&(chroma<27)
  extra|=(z==3)&(hi<61)&(lo<39)
 mask[cv.dilate(extra.astype('uint8'),None,iterations=2)>0]=0
 if k in ('Song','Sight'):
  from stencil import avoid
  avoid(mask,k,n)
 return mask
def collect_pigments(k):
 imgs=[];masks=[]
 for n,v in grab(VIEWS[k]):
  keep=discard(k,n,v)
  data=backmap(n,k,bounds(k))
  if k=='Song' and 2317<=n<=2346:
   amount=np.interp(n,[2317,2320,2322,2327,2331,2336,2342,2346],[1.,.99,.87,.46,.28,.114,.048,0.])
   levels=np.arange(256,dtype=U)
   curve=levels+(249.-levels)*np.power(levels/255.,1.32)*.87*amount
   v=cv.LUT(v,u8(np.interp(levels,curve,levels)))
  pic=cv.remap(v,data,None,cv.INTER_LINEAR)
  m=cv.remap(keep,data,None,cv.INTER_LINEAR)
  imgs.append(pic);masks.append(m)
  if n%7==0:print('reading',k,n,flush=True)
 del data
 a,counts=vote(k,imgs,masks,1.,True)
 del imgs,masks
 gc.collect()
 # Expose the observed areas explicitly so nearby high detail can repair the gaps.
 missing=counts==0
 nearest_paint=nearest(a,missing)
 put(QA/(k+'_raw.png'),nearest_paint);put(QA/(k+'_count.png'),counts)
 dump(k+'_pigments',area(nearest_paint,tuple(i//2 for i in extent(k))))
 dump(k+'_holes',area(u8(missing*255),(extent(k)[0]//2,extent(k)[1]//2)))
 print(k,'painted',np.count_nonzero(counts),'gaps',np.count_nonzero(missing),flush=True)
if __name__=='__main__':collect_pigments(sys.argv[1])
