"""Verify all 15 independently accessible chapter videos against the joined timeline."""
from Studio.check import *
import csv
def sequence(p):
 cmd=[FF,'-nostdin','-xerror','-v','error','-threads','3','-filter_threads','2','-i',str(p),'-map','0:v:0','-vf','scale=256:144:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-pix_fmt','gray','-f','framehash','-hash','sha256','pipe:1']
 rows=sp.check_output(cmd).decode('ascii').splitlines()
 return [s.split(',')[-1].strip() for s in rows if not s.startswith('#') and s]
if __name__=='__main__':
 data=sequence(WATCH/'Remake.mp4')
 assert len(data)==5821
 print('Master: ',len(data),flush=True)
 errors=[]
 with (Q/'movement_check.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['file','first','last','decoded','different_256x144_Y'])
  for a,b in zip(FRAMES,FRAMES[1:]):
   file=WATCH/f'Movement_{a:04d}_{b:04d}.mp4' if a else ROOT/'S01'/'Snowfield_01.mp4'
   v=sequence(file)
   assert len(v)==b-a,(file,len(v))
   diff=[i+a for i,(m,n) in enumerate(zip(v,data[a:b])) if m!=n]
   w.writerow([file.name,a,b-1,len(v),len(diff)]);f.flush()
   print(file.name,len(v),len(diff),diff[:6],flush=True)
   errors.extend(diff)
 assert not errors,errors[:10]
 print('PASS 15 chapters / 5821 frames',flush=True)