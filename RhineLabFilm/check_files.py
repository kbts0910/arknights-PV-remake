"""Run with a stock Python 3.11+ interpreter immediately after unpacking."""
import hashlib,sys
from pathlib import Path
root=Path(__file__).resolve().parent
bad=[]
rows=(root/'SHA256SUMS').read_text('utf8').splitlines()
if not rows:raise ValueError('Empty manifest')
for line in rows:
    expected,name=line.split('  ',1)
    p=(root/name).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        bad.append(name)
        continue
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=expected:bad.append(name)
print('Verified',len(rows)-len(bad),'of',len(rows))
for name in bad:print('Missing or modified:',name)
sys.exit(bool(bad))
