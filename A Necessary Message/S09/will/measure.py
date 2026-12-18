"""Coverage, hold continuity and full-frame comparison statistics."""
from validate import *
from collections import Counter
import hashlib
def measure():
 meta=json.loads((D/'layers.json').read_text(encoding='utf8'))
 tracks=meta['layers'];refs=set(item['file'] for item in tracks)
 output=scene(['layers'])
 assert set(output.byframe)==set(SPAN)
 assert len(set(item['name'] for item in tracks))==len(tracks)
 assert min(item['z'] for item in tracks)>=1 and max(item['z'] for item in tracks)<23.
 for n in HOLD:
  assert np.array_equal(output.render(n-1),output.render(n)),n
 rows=np.vstack([np.loadtxt(str(QA/('both%d_.csv'%n)),delimiter=',') for n in (3549,3588,3628)])
 assert rows[:,0].tolist()==list(SPAN)
 for n in (3588,3628):
  q=list(grab([n-1,n]));row=n-START
  rows[row,-2]=cv.absdiff(q[0][1],q[1][1]).mean()
  rows[row,-1]=cv.absdiff(output.render(n-1),output.render(n)).mean()
 np.savetxt(str(QA/'frames.csv'),rows,delimiter=',',fmt='%.6f',header='frame,MAE_active,RMSE_active,tileP85,tileP95,tileP99,MAE_borders,max_channel,share_gt36,ref_step,new_step')
 report=dict(frames=len(rows),holds=list(HOLD),layers=len(tracks),assets=len(refs),roles=Counter(item['role'] for item in tracks),
   z_max=max(item['z'] for item in tracks),peak_active=max(len(q) for q in output.byframe.values()),max_frame=int(rows[np.argmax(rows[:,1]),0]),
   max_mae=float(np.max(rows[:,1])),mae=float(rows[:,1].mean()),rim_mae=float(rows[:,6].mean()),changed_pixels_gt36=float(rows[:,8].mean()),
   layer_sha256=hashlib.sha256((D/'layers.json').read_bytes()).hexdigest())
 (QA/'summary.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 print(json.dumps(report))
if __name__=='__main__':measure()
