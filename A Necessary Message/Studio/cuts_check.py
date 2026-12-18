"""Compare representative Blender sequence-editor renders to the delivered frames."""
from .master import *
def check():
 d=WATCH/'checks'/'timeline'
 rows=[]
 v=c.VideoCapture(str(WATCH/'Remake.mp4'))
 assert v.isOpened()
 vals=[]
 for file in sorted(d.glob('t????.png')):
  n=int(file.stem[1:])
  target=read(file)
  v.set(c.CAP_PROP_POS_FRAMES,n)
  ok,b=v.read();assert ok
  mae=c.absdiff(target,b).astype('float32').mean()
  print(file.name,target.shape,round(float(mae),3),flush=True)
  vals.append([n,mae])
  rows.append(fit(np.hstack([b,target]),.28))
 v.release()
 save(d/'proof.jpg',np.vstack(rows))
 np.savetxt(d/'proof.csv',vals,delimiter=',',header='frame,video_timeline_mae',fmt='%d,%.5f')
 assert len(vals)==9 and max(q[1] for q in vals)<10.
if __name__=='__main__':check()
