"""Verify registered figures, full-frame handoff and all source exposures.

Usage: python -B S12/song/check.py [inspect|proof|report]
"""
from validate import *
import time
SNAPS={4328,4329,4333,4338,4344,4346,4351,4358,4365,4371,4375,4376,
 4377,4378,4379,4385,4393,4395,4403,4410,4415,4416,4417,4418,
 4419,4421,4425,4433,4440,4444,4449,4458,4465,4469,4470,4473,
 4483,4492,4493,4501,4502,4503,4505,4509,4512,4515,4516,4517,4518,4519,4520}
def inspect(s):
 assert list(sorted(s.byframe))==list(SPAN)
 counts=[len(s.byframe[n]) for n in SPAN]
 print(len(s.layers),'layers',len({t['file'] for t in s.layers}),'artwork',len(SPAN),'exposures')
 print(min(counts),'to',max(counts),'live tracks per frame')
 for n in HOLD:
  def exposed(t):
   return {o['name']:tuple(np.round(k,6)) for o,k in s.byframe[t] if k[3]>.0001}
  a,b=exposed(n-1),exposed(n)
  diff=[tag for tag in sorted(set(a)|set(b)) if a.get(tag)!=b.get(tag)]
  print('hold',n,'matches' if not diff else 'changed '+str(diff[:4]))
  assert not diff
def bridge(s):
 fire=Scene([D.parent/'fire/layers.json'],0,H,0)
 cells=[];rows=[]
 for n,v in grab(range(4326,4330)):
  p=fire.render(n) if n<START else s.render(n)
  stats=[n,cv.absdiff(v,p).mean()]
  if cells:
   stats.extend([cv.absdiff(v,cells[-1][1]).mean(),cv.absdiff(p,cells[-1][2]).mean()])
  else:stats.extend([0.,0.])
  rows.append(stats)
  cells.append((n,v,p))
 print('Handoff',np.round(np.asarray(rows),3))
 np.savetxt(str(QA/'handoff.csv'),rows,delimiter=',',fmt='%.6f',header='frame,MAE,ref_step,new_step')
 tableau(cells,'handoff',w=724)
def report():
 arr=np.loadtxt(str(QA/'proof.csv'),delimiter=',')
 assert np.array_equal(arr[:,0].astype(int),list(SPAN))
 print('all holds',arr[np.isin(arr[:,0],HOLD),:][:,[0,9,10]].tolist())
 for a,b in [(4328,4375),(4376,4378),(4379,4416),(4417,4469),(4470,4517),(4518,4520),(4328,4520)]:
  rows=arr[a-START:b-START+1]
  print(a,b,'MAE,RMSE,P95-tile,P99-tile,rim,gt36,step',np.round(rows[:,[1,2,4,5,6,8,9,10]].mean(0),4))
 assert not np.any(arr[np.isin(arr[:,0],HOLD),10]>.0001)
 assert not np.any(arr[~np.isin(arr[:,0],[START,*HOLD]),10]==0.)
 idx=np.argsort(-np.abs(arr[:,9]-arr[:,10]))[:10]
 print('largest motion deviation',np.round(arr[idx][:,[0,9,10]],3).tolist())
def run():
 t=time.monotonic()
 action=sys.argv[1] if len(sys.argv)>1 else 'proof'
 if action=='report':report();return
 s=scene(['layers'])
 inspect(s)
 if action in ('proof','bridge'):bridge(s)
 if action=='proof':
  score(s,list(SPAN),rows=4,tag='proof',snapshots=SNAPS)
  report()
 print('elapsed',round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':run()
