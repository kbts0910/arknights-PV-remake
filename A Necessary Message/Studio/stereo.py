"""Validate the two final AAC tracks and check for dropouts relative to the stereo guide."""
from Studio.check import *
import csv
def pcm(p):
 buf=sp.check_output([FF,'-nostdin','-v','error','-xerror','-i',str(p),'-vn','-map','0:a:0','-ac','2','-ar','48000','-f','s16le','pipe:1'])
 return np.frombuffer(buf,dtype='<i2').reshape(-1,2)
def rms(a):
 return 10*np.log10(np.maximum(1e-12,np.mean((a.astype('float32')/32768.)**2,axis=0)))
if __name__=='__main__':
 a=pcm(WATCH/'Score.wav')
 b=pcm(WATCH/'Remake.mp4')
 h=pcm(WATCH/'Full_Comparison.mp4')
 assert np.array_equal(b,h)
 assert len(a)==5821*1920 and len(b)>=len(a)
 print('Equal stereo decodes',len(a),len(b))
 differences=[]
 with (Q/'stereo.csv').open('w',newline='') as f:
  w=csv.writer(f)
  w.writerow(['frame','reference_L_dBFS','reference_R_dBFS','output_L_dBFS','output_R_dBFS'])
  for n in range(5821):
   frm=slice(n*1920,(n+1)*1920)
   x=rms(a[frm]);y=rms(b[frm])
   w.writerow([n,*np.round(x,4),*np.round(y,4)])
   differences.extend(abs(x-y)[x>-45.])
 print('40ms channel RMS difference dB: median p95 p99 max',np.percentile(differences,[50,95,99,100]))
 print('Final decoded 48k stereo match, sha256',hashlib.sha256(b).hexdigest())