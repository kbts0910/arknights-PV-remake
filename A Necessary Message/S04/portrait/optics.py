from lens import *
def probes():
 f=np.load(QA/'rim_samples.npz')
 edges,alpha=f['a'],f['b']
 for n in [1327,1334,1351,1387,1417,1444,1476]:
  a=edges[n-1327]
  print(n,'top',a[[0,21,33,38,41,43]].mean(axis=1).round(1).tolist(),'btm',a[[44,46,51,57,66,87]].mean(axis=1).round(1).tolist())
def fit():
 f=np.load(QA/'rim_samples.npz');alpha=f['b']
 def sample(a):
  v=clip((a.astype(U)-19.)/132.)
  v[:,279:]=0
  return area(blur(v,3.1),(153,408))
 def solve(ref,n,seed):
  crit=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,45,1e-5)
  try:
   score,m=cv.findTransformECC(ref,sample(alpha[n-1327][:,:306]),seed.copy(),cv.MOTION_AFFINE,crit,None,5)
   return score,m
  except:return 0.,seed
 ref=sample(alpha[1412-1327][:,:306])
 rows=[]
 for segment in [range(1412,1326,-1),range(1413,1477)]:
  seed=np.eye(2,3,dtype=U)
  for n in segment:
   v,m=solve(ref,n,seed)
   if v>.52:seed=m
   m=m.copy();m[:,2]*=2
   rows.append([n,v,*m.flat])
   if n%17==0:print(n,round(v,2),m.flatten().round(4).tolist(),flush=True)
 np.savetxt(str(QA/'ornament.csv'),sorted(rows),fmt='%.8f',delimiter=',')
def petals():
 info=np.loadtxt(str(QA/'petal.csv'),delimiter=',')
 ns=[1327,1329,1331,1335,1345,1356,1366,1377,1398,1412,1421,1432,1444,1454,1467,1476]
 buf=[]
 for n,v in grab(ns):
  ctr=info[n-1327,2:4]
  x,y=np.int32(np.rint(ctr))
  crop=v[y-51:y+51,x-62:x+62]
  buf.append(block(crop,n,124))
 dump('petal',np.vstack([np.hstack(buf[i:i+4]) for i in range(0,len(buf),4)]))
if __name__=='__main__':probes();petals();fit()
