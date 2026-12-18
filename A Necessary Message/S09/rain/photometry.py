from Studio.layers import *
from functools import lru_cache
D=ROOT/'S09/rain'
PROOF=D/'review'
TAGS=['Near.Palm','Near.Thumb','Right.Index','Right.Heel','Right.Thumb','Crest.Ruffle','Crest.Fist','Sleeve.Torch','Right.Sleeve','Sleeve.Rim','Sleeve.Lapel','Reach.Fan']
def analyze():
 s=Scene([D/'layers.json'],0,1080)
 seq=[]
 for n,a in grab(range(3324,3339),False):
  b=s.render(n)
  v=np.zeros_like(a);k=np.zeros_like(a)
  for o,p in s.byframe[n]:
   if o['z']>=15. and p[3]>.01:draw(v,textures.get(o['file']),p,0)
  valid=v.max(2)<18
  for i,tag in enumerate(TAGS):
   w=np.zeros_like(a)
   pwr=[]
   for o,p in s.byframe[n]:
    if o['name'].startswith(tag) and p[3]>.0:
     draw(w,textures.get(o['file']),p[:3]+[1.,*p[4:]],0)
     pwr.append(p[3])
   if not pwr:continue
   blue,g,r=c.split(w)
   for j,mask in enumerate([(g<81)&(r>145),(g>157)&(r>180),(r>=55)&(r<145)]):
    m=mask&valid
    if m.sum()<90:continue
    v1=a[m].mean(0);v2=b[m].mean(0)
    seq.append([n,i,j,max(pwr),m.sum(),*v1,*v2])
  print(n,flush=True)
 np.savetxt(PROOF/'lightpass.csv',np.array(seq),fmt='%.3f',delimiter=',',header='frame,part,kind,opacity,count,B,G,R,b,g,r')
def see():
 a=np.loadtxt(PROOF/'lightpass.csv',delimiter=',')
 for i,tag in enumerate(TAGS):
  for k,key in enumerate(['red','white','medium']):
   table=a[(a[:,1]==i)&(a[:,2]==k)]
   if not len(table):continue
   print(tag,key,'F'+str(int(table[0,0])),' '.join(str(int(v[7]))+'/'+str(int(v[10])) for v in table))
if __name__=='__main__':
 if 'read' not in sys.argv:analyze()
 see()
