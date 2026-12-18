"""Estimate projection of fractured masonry and compare affine and projective fits."""
from homage import *
def projective(H,points):
 a=np.float64(points).reshape(-1,2)
 p=a@H[:,:2].T+H[:,2]
 return p[:,:2]/p[:,2:3]
def solve(t):
 idx=(t[:,4]<23.)
 x=t[idx,:2];y=t[idx,2:4]
 m,s=c.findHomography(x,y,c.RANSAC,1.35,maxIters=1600,confidence=.999)
 a,f=c.estimateAffine2D(x,y,method=c.RANSAC,ransacReprojThreshold=1.35,maxIters=1100,confidence=.999,refineIters=10)
 delta=y-projective(m,x)
 err=np.linalg.norm(delta,axis=1)
 groups=[]
 for l,t,r,b in [(0,0,704,456),(438,481,671,824),(704,0,1120,555),(935,398,1665,950),(285,836,1014,1080),(1218,200,1839,646)]:
  good=(x[:,0]>=l)&(x[:,0]<r)&(x[:,1]>=t)&(x[:,1]<b)
  if np.any(good):groups.append(np.median(delta[good],axis=0))
  else:groups.append([0.,0.])
 aerr=np.linalg.norm(y-project(x,a),axis=1)
 return m,a,[int(len(x)),int(s.sum()),int(f.sum()),*np.percentile(err,[50,85,95]),*np.percentile(aerr,[50,85,95])],groups

def fitflight():
 tracks=np.load(R/'trajectories.npz')
 stats=[]
 H={}
 for n,e in takes(LO,HI):
  m,a,info,groups=solve(tracks[str(n)])
  if n in [4714,4730,4754,4780,4809]:print(n,np.round(info,3),np.round(m,5),np.round(groups,2),flush=True)
  for t in range(n,e+1):H[t]=m.tolist()
  stats.append([n,*info,*np.array(groups).ravel()])
 (D/'perspective.json').write_text(json.dumps(H),encoding='utf8')
 np.savetxt(R/'perspective.csv',stats,delimiter=',',fmt='%.5f',
 header='n,total,kept,fit_affine,median,p85,p95,amedian,ap85,ap95,rockx,rocky,browx,browy,edgex,edgey,leafx,leafy,armx,army,slabx,slaby',comments='')
@lru_cache(None)
def view(n):return np.array(json.loads((D/'perspective.json').read_text())[str(n)])
def render(im,H,shape=(1920,1080),flags=c.INTER_LINEAR):return c.warpPerspective(im,H,shape,flags=flags,borderMode=c.BORDER_REPLICATE)
def examine():
 src=full(ANCHOR)
 rows=[]
 for n,pic in frames([4714,4730,4747,4760,4768,4780,4798,4809]):
  back=render(src,view(n),flags=c.INTER_CUBIC)
  diff=c.absdiff(pic,back)
  typ=Press(n,pic).mask
  diff[typ>0]=0
  q=fit(u8(diff.astype('float32')*4.2),.3125)
  c.putText(q,str(n),(7,24),0,.57,(67,124,188),1,c.LINE_AA)
  rows.append(q)
 save(R/'World.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]))
if __name__=='__main__':fitflight();examine()
