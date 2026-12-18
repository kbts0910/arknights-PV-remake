"""Vector poster artwork and exposure curves for the two final slates.
The source crop is only used by 'trace'; the player draws local vector paths.
The blue panel and white paper share a fade in front of the entire sign."""
from .measure import *
import sys,json
from html import escape
U=6
BILI=[127,73,255]
BLUE=[215,144,7];WHITE=[254,254,254];INK=[0,0,0]
def paths(alpha,convex=False):
 y,x=np.nonzero(alpha>.1)
 oy=max(0,int(y.min())-4);ox=max(0,int(x.min())-4)
 patch=alpha[oy:y.max()+5,ox:x.max()+5]
 p=c.resize(patch,None,fx=U,fy=U,interpolation=c.INTER_CUBIC)
 profile=(p>=.5).astype('uint8')
 shapes,hierarchy=c.findContours(profile,c.RETR_TREE,c.CHAIN_APPROX_NONE)
 result=[]
 for contour in shapes:
  if c.contourArea(contour)<.9*U*U:continue
  if convex:contour=c.convexHull(contour)
  l=c.approxPolyDP(contour,1.29,True).reshape(-1,2)
  if len(l)<3:continue
  a=np.round((l+.5)/U+[ox,oy],3)
  result.append(a.tolist())
 return result
def components(alpha,groups,colour,force=False):
 count,k,stats,center=c.connectedComponentsWithStats(np.uint8(alpha>.535))
 result={}
 for label,nums in groups.items():
  mask=np.isin(k,nums).astype('uint8')
  cover=c.dilate(mask,np.ones((3,3),'uint8'))
  data=paths(alpha*cover,force)
  assert data,label
  result[label]=dict(fill=colour,paths=data)
 return result
def extract():
 def median(ns):
  return np.median([read(T/f'card_{n}.png') for n in ns],axis=0).astype('float32')
 first=median([5725,5734,5742])
 second=median([5785,5790,5800])
 # Use luma to trace edges because the colour planes are subsampled.
 def luma(q):return c.cvtColor(q,c.COLOR_BGR2GRAY)
 print('Discovering closed outlines')
 # Limiting alpha to its home component avoids colour fringes joining
 # the dots to the stems on the two very narrow adjacent letters.
 fg=unit(first[:,:,2]/255.)
 a=(first[:,:,2]>135).astype('uint8')
 _,cc,stats,_=c.connectedComponentsWithStats(a)
 groups={'b_1':[1],'i_1':[11,14,21],'l_1':[3],'i_2':[15,16,22],
         'b_2':[2],'i_3':[12,17,23],'l_2':[4],'i_4':[18,19,24],
         'You':[5,6,8,13,20,25],'Xi':[7,9,10]}
 # Associate strokes by their measured centres to tolerate the subpixel
 # shifts of the two repeated sets of glyphs.
 allg={k:[] for k in groups}
 for i,(x,y,w,h,cnt) in enumerate(stats[1:],1):
  if cnt<35:continue
  cx=x+w*.5
  j=int(cx>=258.)
  u=cx-151.*j
  label=('You' if cx<545 else 'Xi') if cx>430 else    ('b_'+str(1+j) if u<182 else 'i_'+str(1+2*j) if u<212 else 'l_'+str(j+1) if u<235 else 'i_'+str(2+2*j))
  allg[label].append(i)
 d={}
 fg=unit((luma(first)-1.1)/132.)
 for label,idx in allg.items():
  mask=c.dilate(np.isin(cc,idx).astype('uint8'),np.ones((3,3),'uint8'))
  d[label]={'fill':BILI,'paths':paths(fg*mask)}
  assert d[label]['paths']
 print('Logo',[(n,len(a['paths'])) for n,a in d.items()])
 # The outer shape is rounded in the supplied drawing. Fill the full
 # white stock under the other cutouts so they remain repositionable.
 v=unit(luma(second)/254.)
 outer=(v>.47).astype('uint8')
 contours,_=c.findContours(outer,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)
 shape=max(contours,key=c.contourArea)
 hull=c.convexHull(shape)
 a=c.drawContours(np.zeros_like(outer),[hull],0,1,-1)
 inside=c.erode(a,np.ones((5,5),'uint8'))
 base=np.maximum(v,inside.astype('float32'))
 rating={'Paper':dict(fill=WHITE,paths=paths(base,True))}
 # Ink blue has very low R. The outer stroke isolates it from black.
 b=unit((253.-second[:,:,2])/246.)*inside
 b[:93]=0;b[401:]=0;b[:,:237]=0;b[:,521:]=0
 # Fill the holes for the number and the small publisher initials.
 rim=(b>.50).astype('uint8')
 contours,_=c.findContours(rim,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)
 support=c.drawContours(np.zeros_like(rim),[max(contours,key=c.contourArea)],0,1,-1)
 panel=np.maximum(b,c.erode(support,np.ones((5,5),'uint8')))
 rating['Blue']=dict(fill=BLUE,paths=paths(panel,True))
 # Classify serif glyphs by their horizontal position on the baseline.
 fg=np.zeros_like(v)
 fg[135:383,269:501]=unit((second[135:383,269:501,2]-8.)/244.)
 cnt,lbl,stats,_=c.connectedComponentsWithStats((fg>.535).astype('uint8'))
 for i,(x,y,w,h,pixels) in enumerate(stats[1:],1):
  if pixels<39:continue
  name=(['One','Two','Plus'][int(x>332)+int(x>428)] if y<295 else 'Publisher_'+str(x))
  mask=c.dilate((lbl==i).astype('uint8'),np.ones((3,3),'uint8'))
  rating[name]=dict(fill=WHITE,paths=paths(fg*mask))
 for x1,x2,name in [(249,321,'Shi'),(321,382,'Ling'),(382,445,'Ti'),(445,508,'Shi2')]:
  a=np.zeros_like(v);a[403:467,x1:x2]=1.-v[403:467,x1:x2]
  rating['Caption_'+name]=dict(fill=INK,paths=paths(a))
 print('Rating',list(rating))
 (D/'vectors.json').write_text(json.dumps([d,rating],ensure_ascii=False),encoding='utf8')
 def fade(r,a,b,col):
  ref=np.median(r[(r[:,0]>=a+16)&(r[:,0]<b-15),col])
  return [[int(n),round(float(unit(val/ref)),6)] for n,val in r[(r[:,0]>=a)&(r[:,0]<=b)][:,[0,col]]]
 data=np.loadtxt(T/'slates.csv',delimiter=',')
 fades=[fade(data,5697,5768,3),fade(data,5771,5819,2)]
 (D/'exposure.json').write_text(json.dumps(fades,indent=1),encoding='utf8')
def publish():
 patterns=json.loads((D/'vectors.json').read_text(encoding='utf8'))
 fades=json.loads((D/'exposure.json').read_text(encoding='utf8'))
 st=Stack(D,FIRST,LAST,0,(1920,1080))
 ink=np.zeros((540,760,3),'uint8')
 black=save(A/'Fade.png',ink)
 # Provide a tiny background marker for every black frame in Blender.
 st.still('Leader',save(A/'Black.png',ink[:4,:4]),.1,x=0,y=0)
 for i,(glyphs,keys) in enumerate(zip(patterns,fades)):
  title=['Games','Guidance'][i]
  paths=['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="540" viewBox="0 0 760 540">']
  for j,(name,o) in enumerate(glyphs.items()):
   bg=np.zeros((540*U,760*U),'uint8')
   dims=[np.rint(np.array(p)*U-.5).astype('int32') for p in o['paths']]
   c.fillPoly(bg,dims,255)
   mask=c.resize(bg,(760,540),interpolation=c.INTER_AREA)
   mask=c.GaussianBlur(mask,(3,3),.53 if i==0 else .39)
   x,y,w,h=c.boundingRect(mask)
   art=np.zeros((h+4,w+4,4),'uint8')
   art[:,:,:3]=o['fill']
   art[2:h+2,2:w+2,3]=mask[y:y+h,x:x+w]
   f=save(A/(name+'.png'),art)
   st.still(title+'_'+name,f,1.+j*.05,keys[0][0],keys[-1][0],580+x-2,270+y-2)
   commands=['M '+' L '.join(str(x)+' '+str(y) for x,y in path)+' Z' for path in o['paths']]
   colour='#%02x%02x%02x'%tuple(o['fill'][::-1])
   paths.append('<path id="'+escape(name)+'" fill="'+colour+'" fill-rule="evenodd" d="'+' '.join(commands)+'"/>')
  st.track('Dissolve_'+title,black,5.9,[[n,580,270,1.,1.-a,0.] for n,a in keys])
  (D/(title+'.svg')).write_text('\n'.join(paths+['</svg>']),encoding='utf8')
 st.dump()
def check():
 sc=Scene([D/'layers.json'],origin=0,h=1080)
 out=[]
 for n,q in grab([5625,5696,5697,5702,5713,5725,5758,5768,5769,5770,5771,5777,5790,5810,5816,5819,5820],False):
  t=sc.render(n)
  e=c.absdiff(t,q)
  print(n,round(e.mean(),4),round(e[270:810,580:1340].mean(),4),int(e.max()),flush=True)
  if n in (5702,5725,5777,5790):
   out.append(fit(np.hstack([q,t]),.295))
   if n in (5725,5790):
    tile=np.s_[305:775,620:1300]
    save(T/f'proof_{n}.png',np.hstack([q[tile],t[tile]]))
 save(T/'slates.jpg',np.vstack(out))
if __name__=='__main__':
 if 'trace' in sys.argv:extract()
 publish();check()
