"""Join the approved exposures locally. Run decode and A/V tests against
the same outputs that will be opened by the review page."""
from pathlib import Path
import sys,subprocess as sp,time
from datetime import datetime
from . import master,check
def say(*msg):print(datetime.now().isoformat(timespec="seconds"),*msg,flush=True)
def deliver():
 before=time.time()
 say("Join")
 master.join()
 say("Ready for review encode")
 # Stream this pass concurrently with the dual encoder, so the remade
 # images tested below are decoded from the final muxed file.
 with open(master.ROOT/'Session08'/'rendercheckFinal.log','w') as log:
  p=sp.Popen([sys.executable,'-u','-c',"from Studio.check import *;stream(WATCH/'Remake.mp4',(1920,1080))"],cwd=master.ROOT,stdout=log,stderr=sp.STDOUT)
  try:master.review()
  finally:assert p.wait()==0
 say("Audit dual")
 for mode in ['compare','report']:
  sp.run([sys.executable,'-u','-m','Studio.check',mode],cwd=master.ROOT,check=True)
 say("Completed",round(time.time()-before,1))
if __name__=='__main__':
 ref=check.Q/(master.SOURCE.stem+'_luma.tmp')
 if not ref.is_file() or ref.stat().st_size!=5821*256*144 or ref.stat().st_mtime<master.SOURCE.stat().st_mtime:check.stream(master.SOURCE,(1920,1080))
 deliver()
