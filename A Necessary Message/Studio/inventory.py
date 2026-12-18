"""Index finished media and Blender entry points for local backup checks."""
import hashlib,csv,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
w=root/'Watch'
inventory=w/'checks'/'inventory.csv'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build():
 files=[root/'README.md',root/'A Necessary Message.mp4',root/'S01/Compare.html',root/'S01/Snowfield_01.mp4',root/'S01/Full_Comparison.mp4',*root.glob('S??/*.blend'),*root.glob('S??/README.md'),*w.glob('*.mp4'),*w.glob('*.md'),*w.glob('*.blend'),*w.glob('*.html'),w/'Score.wav',w/'cuts.js',w/'Review.csv',*(w/'checks/stills').glob('F*.png')]
 temp=inventory.with_suffix('.tmp')
 with temp.open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerow(['file','bytes','sha256'])
  for i,p in enumerate(sorted(set(files)),1):
   a=p.stat()
   h=digest(p)
   assert a.st_mtime_ns==p.stat().st_mtime_ns
   wr.writerow([p.relative_to(root).as_posix(),a.st_size,h]);f.flush()
   print(i,p.name,flush=True)
 temp.replace(inventory)
 print('Completed',i,flush=True)
def verify():
 with inventory.open(encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):
   p=(root/r['file']).resolve()
   if not p.is_relative_to(root) or not p.is_file() or int(r['bytes'])!=p.stat().st_size or digest(p)!=r['sha256']:raise ValueError(r['file'])
 print('PASS')
if __name__=='__main__':
 if sys.argv[1:]==['build']:build()
 else:verify()