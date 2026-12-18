"""Read vertical hand-lettering positions independently of camera and rubble."""
from probe import *
# Canonical left, right, height, reference exposure, reference origin y.
TYPE={
 'THE':(76,550,248,4578,400),
 'EARTH':(1205,1888,248,4574,460),
 'RIVERS':(1150,1891,248,4578,395),
 'DYNASTIES':(0,650,283,4638,380),
 'UNDER':(1314,1772,160,4638,504),
 'SUN':(1260,1638,248,4699,414),
 'FOR':(0,458,237,4809,42),
 'PEACE':(666,1465,237,4809,42),
 'WILL':(470,939,240,4809,248),
 'COME':(1145,1920,240,4809,248)}
def groups(n):
 if n<4619:
  yield 'THE',n<4523 or 4572<=n<=4573
  if n>=4524:yield ('EARTH',n<4526) if n<4575 else ('RIVERS',n<4577)
 elif n<4689:
  yield 'DYNASTIES',n>=4686
  yield 'UNDER',n>=4686
 elif n<4714:yield 'SUN',n<4691
 elif n>=4762:
  for label in ('FOR','PEACE','WILL','COME'):yield label,n<4764
def title(src,red=False):
 b,g,r=c.split(src)
 if red:return c.subtract(c.subtract(r,g),c.absdiff(g,b)) # painted vermilion
 return c.min(c.min(r,g),b)
def plate(src,red=False):
 return fade(title(src,red).astype('float32'),35,94) if red else fade(title(src).astype('float32'),91,204)
def reader(img,k,y):
 x,r,h,nref,yref=TYPE[k]
 # Pad partially exposed type at frame boundaries.
 u=np.zeros((h,r-x),img.dtype)
 t,b=max(0,y),min(img.shape[0],y+h)
 if t<b:u[t-y:b-y]=img[t:b,x:r]
 return u
def templates():
 d={}
 for n,img in frames([p[3] for p in TYPE.values()]):
  for label,(l,r,h,nref,y) in TYPE.items():
   if n!=nref:continue
   p=reader(paper(img),label,y).astype('float32')
   if label=='SUN':p[:,236:]=0
   if label=='DYNASTIES':p[:60,430:548]=0
   d[label]=blur(p,1.5)
 return d
def match(proto,pic):
 h=proto.shape[0]
 q=np.pad(pic,((h,h),(0,0)))
 a=c.matchTemplate(q,proto,c.TM_CCORR_NORMED).ravel()
 return a
def find(a,lo,hi,h):
 i=int(np.argmax(a[lo+h:hi+h])+lo+h)
 return i-h,round(float(a[i]),4)
def motion():
 proto=templates()
 coords={}
 info={}
 count={};summed={}
 for label,(x,r,h,*_) in TYPE.items():
  summed[label]=np.zeros((h,r-x),'float32');count[label]=0
 for n,img in frames([n for n,e in takes() if list(groups(n))]):
  paths={};certainty={}
  for label,red in groups(n):
   x,r,h,nref,yref=TYPE[label]
   field=plate(img[:,x:r],red)
   score=match(proto[label],field)
   if label=='DYNASTIES':
    y,s=find(score,0,813,h)
    rows=[(y,s)]
    for sign in [-1,1]:
     estimate=y+sign*661
     if estimate+h<-30 or estimate>=1110:continue
     lo=max(-h+1,estimate-38);hi=min(1080,estimate+39)
     pos,value=find(score,lo,hi,h)
     if value>.093:rows.append((pos,value))
   elif label=='UNDER':
    rows=[]
    for yy in paths['DYNASTIES']:
     p=yy+124
     if p+h<0 or p>=1080:continue
     pos,s=find(score,max(-h,p-5),min(1080,p+6),h)
     rows.append((pos if s>.13 else p,s))
   else:
    y,s=find(score,yref-148,yref+158,h)
    rows=[(y,s)]
    if label=='THE' and n==4572:rows.append((457,0.0))
   paths[label]=[y for y,s in sorted(rows)]
   certainty[label]=[s for y,s in sorted(rows)]
   for y,s in rows:
    if s<.48 or red or y<0 or y+h>1080:continue
    summed[label]+=field[y:y+h]
    count[label]+=1
  coords[n]=paths
  info[n]=certainty
  if n in SAMPLES or min((v for a in certainty.values() for v in a),default=1.)<.24:print(n,paths,certainty,flush=True)
 print('PAPER',count)
 for n in POSE:
  if n-1 in coords:coords[n]=coords[n-1]
 (D/'typography.json').write_text(json.dumps(coords,indent=1,sort_keys=True),encoding='utf8')
 (R/'confidence.json').write_text(json.dumps(info,indent=1,sort_keys=True),encoding='utf8')
 for k,s in summed.items():save(D/'type'/(k+'.png'),u8(255.*s/max(1,count[k])))
if __name__=='__main__':motion()
