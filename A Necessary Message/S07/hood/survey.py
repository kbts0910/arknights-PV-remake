"""Measure the turn, snowline, blurred sword and drifting camera independently."""
from camera import *
HOLDS=[2491,2515,2540,2564,2588,2613,2637,2662,2686]
def hold(n):return n-1 if n in HOLDS else n
def sheets(group,ids,wid,cut):
 out=[]
 for n,b in active(ids):
  piece=b[cut]
  tile=fit(piece,wid/piece.shape[1])
  c.putText(tile,str(n),(4,20),0,.58,(10,35,184),1,c.LINE_AA)
  out.append(tile)
 for j in range(0,len(out),16):
  part=out[j:j+16]
  while len(part)%4:part.append(np.zeros_like(part[0]))
  canvas=np.vstack([np.hstack(part[i:i+4]) for i in range(0,len(part),4)])
  save(R/f'{group}_{j//16}.jpg',canvas)
def survey():
 sheets('Neck',[2482,2486,2490,2496,2502,2508,2514,2520,2526,2532,2538,2544,2550,2556,2562,2568],357,np.s_[:,447:1572])
 sheets('Turn',range(2567,2599),357,np.s_[:,447:1572])
 sheets('Far',range(2603,2680,5),290,np.s_[295:522,12:370])
if __name__=='__main__':survey()
