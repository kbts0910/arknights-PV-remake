"""Sequential proof renders for a single workstation. Do not overlap high
memory Blender processes. Each file is saved with all its drawings packed
before reducing the scene in RAM for the test frames."""
from pathlib import Path
from datetime import datetime
import sys,subprocess as sp,time
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'Session08'
def run(key,frames):
 print(datetime.now(),key,'start',flush=True)
 head=[r'E:\blender\blender.exe','--background','--factory-startup','--threads','6','--python-exit-code','1','--python']
 if key=='S01':
  opts=['build_scene.py','--','.']
  cwd=ROOT/'S01'
  log=cwd/'review'/'v9_lift.log'
 else:
  opts=[r'Studio\build.py','--',key]
  cwd=ROOT
  log=LOG/f'blender_{key}c.log'
 with open(log,'w') as f:
  proc=sp.run(head+opts+[str(n) for n in frames],cwd=cwd,stdout=f,stderr=sp.STDOUT)
 print(datetime.now(),key,proc.returncode,flush=True)
 return proc.returncode
if __name__=='__main__':
 tests={'S01':[362,365,487],'S02':[810,822,829],'S06':[2422,2444,2463],'S07':[2855,2856,2858],'S05':[1900,1901,1922,1923],'S03':[1097,1105,1106,1107,1118]}
 failed=[]
 for key in sys.argv[1:]:
  if run(key,tests[key]):failed.append(key)
 if failed:raise RuntimeError(failed)
