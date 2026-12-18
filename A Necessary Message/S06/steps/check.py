from .lighttable import *
def show_joint(ns,idx):
 def raw(n):return np.load(DIR/f'p{n}.npy')
 debug(ns[:12],raw,f'stat_{idx}')
 diagnostic(ns,raw,f'delta_{idx}',2,.344)
 for n in ns[1::3]:
  save(Q/f'detail_{n}.jpg',render_pair(n,*raw(n),2,True))
if __name__=='__main__':
 for k,ns in enumerate(([2404,2408,2411,2414,2416,2419,2422,2424,2427,2432,2434,2437],[2440,2444,2447,2449,2453,2457,2460,2463,2467,2471,2474,2480])):
  show_joint(ns,k)
