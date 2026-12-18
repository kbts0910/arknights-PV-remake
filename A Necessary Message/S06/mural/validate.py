"""Check every visual exposure for bounds, assets, frame coverage and valid separation."""
from camera import *
import struct
def pngsize(file):
 with file.open('rb') as f:h=f.read(26)
 assert h[:8]==b'\x89PNG\r\n\x1a\n',file
 w,g=struct.unpack('>II',h[16:24])
 return w,g,h[25]
def check():
 data=json.loads((D/'layers.json').read_text(encoding='utf8'))
 optic=json.loads((D/'optics.json').read_text(encoding='utf8'))
 layers=data['layers'];plates=optic['layers']
 frames={n:[] for n in SPAN}
 files=set();count=0
 for o in layers+plates:
  f=PROJECT/o['file'];files.add(f)
  assert f.parent in (ART,D/'optics'),f
  w,h,t=pngsize(f)
  assert w>0 and h>0 and t in (2,6)
  a,b=o['keys'][0][0],o['keys'][-1][0]
  assert START<=a<=b<=END and 1.<=o['z']<=23.,o
  assert all(p[0]<q[0] for p,q in zip(o['keys'],o['keys'][1:]))
  assert np.isfinite(np.asarray(o['keys'])).all()
  for n in range(a,b+1):frames[n].append(o)
  count+=len(o['keys'])
  if f.parent==D/'optics':
   for n,x,y,s,opacity,turn in o['keys']:
    top=y+256.
    assert top>=132 and top+h*s<=948 and not turn
 for n,active in frames.items():
  back=[o for o in active if o['name'].endswith('_Ground')]
  assert len(back)==1 and back[0]['group']==shot(n)
  o=back[0]
  w,h,_=pngsize(PROJECT/o['file'])
  _,x,y,s,opacity,angle=o['keys'][n-o['keys'][0][0]]
  q=transform(corners(0,132,1919,947),inv(sr(s,x,y+256,angle)))
  assert inside(q,(0,0,w-1,h-1)).all(),(n,q,w,h)
  assert any('_North_' in o['name'] for o in active)
  assert any('_South_' in o['name'] for o in active)
 assert np.load(str(D/'mesh.npz'))['uv'].shape==(269,54,96,2)
 z=np.load(str(D/'lens.npz'))
 assert z['lut'].shape==(269,1,256,3) and z['disc'].shape==(269,41,96,2)
 report=dict(first=START,last=END,covered=len(frames),layers=len(layers),optional_plates=len(plates),png_files=len(files),keys=count,shots={})
 for k in SHOTS:
  a=np.loadtxt(str(QA/(k+'_scores.csv')),delimiter=',')
  v=a[a[:,0]<2394]
  report['shots'][k]=dict(sampled=len(a),scored=len(v),mae=round(v[:,1].mean(),3),psnr=round(v[:,2].mean(),3),mae384=round(v[:,3].mean(),3),worst=int(v[np.argmax(v[:,1]),0]))
 (QA/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 print(report)
if __name__=='__main__':check()
