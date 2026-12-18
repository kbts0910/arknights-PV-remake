from measure import *
from collections import Counter
raw=read()
base=json.loads((S/'v2/scene.json').read_text())['layers']
v2=[l for l in base if l['name'].startswith(('A04_','B04_'))]
def matte(g,b):
 m=np.maximum(0,(184.-g)/165.)**1.5
 y,x=np.mgrid[:196,:196]
 box=((x-94)/68)**2+((y-95)/88)**2<1 if b else ((x-88)/43)**2+((y-77)/50)**2<1
 return m*box
def measure(im,b):
 y,x=np.mgrid[:196,:196]
 rows=[(42,91,65,132),(107,144,28,144)] if b else [(46,76,75,124),(82,105,41,119)]
 out=[]
 for lo,hi,l,r in rows:
  q=im[lo:hi,l:r].sum(0)
  xx=np.arange(l,r)
  mx=xx@q/(q.sum()+1e-5)
  out.extend([mx,np.sqrt(q@(xx-mx)**2/(q.sum()+1e-5))])
 return np.array(out)
def tex(l):
 return cv.imread(str(S/l['file']),-1)
def rootmat(k,b):
 n,x,y,z,a,ang=k
 return np.array([[z/s(n,b),0,(x-path(n,b)[0])/s(n,b)+105],[0,z/s(n,b),(y-256-path(n,b)[1])/s(n,b)+60]])
def proxy(img,mat):
 g=cv.cvtColor(img,cv.COLOR_BGRA2GRAY)
 return cv.warpAffine(np.maximum(0,(184.-g)/165.)**1.5*(img[:,:,3]/255),mat,(196,196))
def samplekey(t,b):
 reg=[l for l in v2 if l['file']==('stride/coat_%d.png'%t)]
 k=min([k for l in reg for k in l['keys']],key=lambda k:abs(k[0]-t))
 return tex(reg[0]),rootmat(k,b)
def catalog(b):return sorted({int(l['file'].split('_')[-1][:-4]) for l in v2 if l['name'].startswith(('B' if b else 'A')+'04_Collar_')})
if __name__=='__main__':
 for b in (False,True):
  samples=[measure(matte(raw[n],b),b) for n in (range(232,324) if b else range(92,217))]
  print('source avg std',np.mean(samples,0).round(1),np.std(samples,0).round(1))
  for t in catalog(b):
   a,m=samplekey(t,b)
   print(t,measure(proxy(a,m),b).round(2))

