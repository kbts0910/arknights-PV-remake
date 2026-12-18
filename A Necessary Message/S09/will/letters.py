"""Optional letter-by-letter cutouts for the legible parts of the red type.

The extreme expanding prints and overlapping arrival stay grouped because
there is no unique pixel-to-letter assignment there. Replace title.json with
letters.json when assembling a fine type rig. No files under art/ are edited.
"""
from validate import *
CONTROLS={
 # F3568: cut at the head serif, cut at the foot.
 'THE':((120,120),(242,235)),
 'WILL':((1628,1632),(1693,1678),(1811,1783)),
 'TO':((412,414),),
 'SURVIVE':((887,889),(1011,1006),(1122,1135),(1241,1246),(1303,1296),(1424,1409))}
def pose(item):
 n,x,y,*_=item['keys'][0]
 q=cv.imread(str(PROJECT/item['file']),cv.IMREAD_UNCHANGED)
 return n,int(round(x)),int(round(y+256)),q
def sample(item):
 n,x,y,q=pose(item)
 out=np.zeros((450,2050),np.uint8)
 out[y-500:y-500+q.shape[0],x+65:x+65+q.shape[1]]=q[:,:,3]
 return out
def shift(template,chart):
 bounds=crop(template,0,96.)
 l,t,r,b=bounds
 xx=57
 a=template[t:b,l:r]
 b=chart[t:b,l-xx:r+xx]
 cost=cv.matchTemplate(b,a,cv.TM_CCORR_NORMED)
 return int(cv.minMaxLoc(cost)[3][0]-xx)
def seam(a,b,alpha):
 h,w=alpha.shape
 center=np.linspace(a,b,h)
 x0=max(1,int(np.floor(center.min()-27.)))
 x1=min(w-1,int(np.ceil(center.max()+27.)))
 slope=np.arange(x0,x1)[None,:]-center[:,None]
 energy=blur(alpha.astype(U)/255.,.69)[:,x0:x1]
 e=energy**1.35+.00115*slope*slope
 parent=np.zeros(e.shape,np.int32)
 last=e[0].copy()
 sx=np.arange(e.shape[1])
 for i in range(1,h):
  pad=np.pad(last,2,mode='edge')
  candidates=np.stack([pad[j:j+len(last)]+abs(j-2)*.036 for j in range(5)])
  steps=np.argmin(candidates,axis=0)
  parent[i]=np.clip(sx+steps-2,0,len(sx)-1)
  last=e[i]+candidates[steps,sx]
 out=np.zeros(h,np.int32)
 out[-1]=np.argmin(last)
 for i in range(h-1,0,-1):out[i-1]=parent[i,out[i]]
 return x0+out
def create(target):
 f=D/'title.json'
 objects=json.loads(f.read_text(encoding='utf8'))['layers']
 ref={obj['word']:sample(obj) for obj in objects if obj['keys'][0][0]==3568}
 local=Plan();preview=np.zeros((445,1920,3),np.uint8)
 for obj in objects:
  n,x,y,im=pose(obj)
  if not 3557<=n<=3585:
   local.layers.append(obj);continue
  word=obj['word']
  delta=shift(ref[word],sample(obj))
  h,w=im.shape[:2]
  bins=np.zeros((h,w),np.uint8)
  for a,b in CONTROLS[word]:
   curve=seam(a+delta-x,b+delta-x,im[:,:,3])
   bins+=np.uint8(np.arange(w)[None,:]>=curve[:,None])
  restored=np.zeros((h,w),np.uint8)
  for i,ch in enumerate(word):
   matte=im[:,:,3]*(bins==i)
   restored+=matte
   name='Glyph.%s.%d.%s.%d'%(word,i+1,ch,n)
   img=im.copy()
   img[:,:,3]=matte
   l,t,r,b=crop(matte,pad=3,epsilon=0.)
   item=img[t:b,l:r].copy()
   fn=target/(name+'.png')
   put(fn,item)
   file=fn.relative_to(PROJECT).as_posix()
   keylist=[key(q[0],x,y) for q in obj['keys']]
   local.place(name,(file,l,t),obj['z']+.0001*i,keylist,role='glyph',word=word,letter=ch)
   if n==3568:
    rgb=U([(i*41+44)%160+95,(i*94+116)%160+95,(i*137+31)%160+95])
    region=preview[y-503:y-503+h,x:x+w]
    region[:]=u8(U(region)+rgb*U(matte[:,:,None])/255.)
  assert np.array_equal(restored,im[:,:,3])
 local.finish('letters')
 dump('glyphs',preview)
 candidates=scene(['letters'])
 grouped=scene(['title'])
 for n in range(3549,3588):
  assert np.array_equal(candidates.render(n),grouped.render(n)),n
 print('All 39 grouped print and letter-level exposures match.')
def main():
 target=D/'letters';target.mkdir(exist_ok=True)
 create(target)
if __name__=='__main__':main()
