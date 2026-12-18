"""Independent cel exposures on a single head rail."""
from .coat import *
def curtain(n):
 return 816. if n<4869 else [803.7,787.5,770.6,753.6,735.4,710.7,672.2,620.8,557.7,483.85,400.24,308.62,210.2,106.85,106.85][n-4869] if n<4884 else 0.
def actual(n):return n-1 if n in (4834,4859,4883) else n
def locks(n):
 # The wind runs across to the right before curling inwards around the head.
 # Hold a drawing for two frames including in the low-contrast intro.
 k=number(n)-number(4848)
 if n<4848:return POSES[(k//2)%10]
 if 4858<=n<4865:return [4857,4857,4854,4852,4850,4848,4865][n-4858]
 if n>4874:return [4874,4872,4872,4870,4870,4868,4868,4866,4866][n-4875]
 return min(POSES,key=lambda x:abs(n-x))
def cuts(n):
 a=pieces(actual(n))
 a['Crown']=np.zeros((H,W),'uint8')
 a['Crown'][13:150,209:420]=read(MATERIAL/f'curls_{locks(n)}.png')
 return a
def field(n,m):
 x,y,s=position(n)
 return c.warpAffine(m,np.array([[s,0.,x],[0.,s,y]]),(1920,816),flags=c.INTER_LINEAR)
@lru_cache(3)
def body(n):
 return field(n,np.maximum.reduce(list(cuts(n).values())))
def rgba(p,col):
 a=np.empty((*p.shape,4),'uint8');a[:,:,:3]=col;a[:,:,3]=p
 return a
def install(st):
 # The crown, neck, collar and hands are individually replaceable.
 import hashlib
 shared={};clips={}
 for n in range(4811,4884):
  x,y,s=position(n)
  for z,(name,m) in enumerate(cuts(n).items()):
   l,t,w,h=c.boundingRect(m)
   if y+t*s>=curtain(n)+3 or y+(t+h)*s<=-3:continue
   l-=3;t-=3
   p=m[t:t+h+6,l:l+w+6]
   ident=(name,hashlib.md5(p.tobytes()).hexdigest())
   if ident not in shared:
    a=c.GaussianBlur(p,(5,5),.67 if name!='Crown' else .43)
    shared[ident]=save(A/'traveller'/f'{name}_{n}.png',rgba(a,(10,9,10)))
   start=clips.get(name)
   if not start or start[0]!=ident or start[1][-1][0]!=n-1:
    if start:st.track('Person_'+name+'_'+str(start[1][0][0]),shared[start[0]],start[2],start[1])
    clips[name]=[ident,[],20+z*.11]
   clips[name][1].append([n,x+l*s,y+t*s,s,1.,0.])
 for name,(ident,keys,z) in clips.items():st.track('Person_'+name+'_'+str(keys[0][0]),shared[ident],z,keys)
 # The last wipe passes in front of the shoulder but behind the typography.
 wipe=rgba(np.full((828,1940),255,'uint8'),(9,9,9))
 wipe[:4,:,3]=np.uint8([0,9,66,186])[:,None]
 st.track('Curtain',wipe,24,[[n,-10,curtain(n)-4,1,1,0] for n in range(4869,4895)])
if __name__=='__main__':
 st=Stack(D,4811,4894);install(st);st.dump('traveller.json')
 print(len(st.layers))
