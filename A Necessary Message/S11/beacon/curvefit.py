"""Calibrate the S-curve used before and after an optical dissolve.
Only a small set of colour pairs enter the fit. No spatial information
or reference pictures are retained in the grade.
"""
from bronze import *
NODES=np.float64([0,10,18,28,40,55,72,91,111,132,154,175,193,210,224,237,246,255])
RATE=np.float64([.099,.196,.298,.393,.494,.593,.69,.782,.876,.954])
RANGE=np.arange(256)
def fitchannel(data,q,channel,initial=None):
 # Solve for a monotone response L with L(exposure) interpolating
 # L(outgoing) and L(incoming). Do not alter the two extreme stops.
 nodes=NODES
 eye=np.eye(len(nodes))
 span=np.diff(eye,axis=0)/np.diff(nodes)[:,None]
 bend=np.diff(span,axis=0)*14.
 lookup=np.array([np.interp(RANGE,nodes,row) for row in eye]).T
 if initial is None:initial=nodes.copy()
 old=initial.copy()
 for _ in range(3):
  C=np.zeros((len(nodes),len(nodes)))
  for row,alpha in zip(data,q):
   a,b,z=(v[:,channel] for v in row)
   M=lookup[z]-(1-alpha)*lookup[a]-alpha*lookup[b]
   error=M@old
   valid=1./(1.+(error/5.)**2)
   C+=M.T@(valid[:,None]*M)
  t=len(data)*len(data[0][0])/81000.
  P=C+t*(43.*bend.T@bend+4.4*eye)
  w=t*4.4*nodes
  P[0,0]+=1.e8;P[-1,-1]+=1.e8;w[-1]+=1.e8*255.
  result=np.linalg.solve(P,w)
  slopes=np.clip(np.diff(result)/np.diff(nodes),.29,2.1)
  rise=slopes*np.diff(nodes)
  old=np.r_[0.,np.cumsum(rise)]*(255./rise.sum())
 return old
def solve(data):
 q=RATE.copy()
 rows=[NODES.copy() for _ in range(3)]
 for j in range(4):
  rows=[fitchannel(data,q,k,rows[k]) for k in range(3)]
  table=np.stack([np.interp(RANGE,NODES,r) for r in rows],axis=1)
  for i,(src,dst,measured) in enumerate(data):
   a,b,z=[table[t,np.arange(3)] for t in (src,dst,measured)]
   sigma=q[i]
   error=(1.-sigma)*a+sigma*b-z
   weight=1./(1.+(error/6.)**2)
   change=np.sum(weight*(z-a)*(b-a))/np.sum(weight*(b-a)**2)
   q[i]=np.clip(.88*change+.12*RATE[i],.005,.996)
  print('rates',j,np.round(q,4),flush=True)
 print('nodes',np.round(rows,1),flush=True)
 for i,(src,dst,measured) in enumerate(data):
  a,b=[table[t,np.arange(3)] for t in (src,dst)]
  mixed=a+(b-a)*q[i]
  guess=np.column_stack([np.interp(mixed[:,k],rows[k],NODES) for k in range(3)])
  err=np.abs(guess-measured)
  print(A1+1+i,'MAE',np.round(err.mean(0),2),np.round(np.percentile(err,[85.,95.,99.8]),2),flush=True)
 return q,rows
def gather(a,b):
 left=palace(0);right=palace(1)
 samples=[]
 for n,z in frames(range(a,b+1)):
  src,dst=left.render(n),right.render(n)
  samples.append([p[9::15,10::14].reshape(-1,3).copy() for p in [src,dst,z]])
 return samples
def build():
 data=gather(A1+1,B0-1)
 return solve(data)
if __name__=='__main__':build()
