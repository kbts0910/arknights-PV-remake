"""Read every presentation frame with FFmpeg. Check framing, PTS,
the encoded music, and direct correspondence of both viewing slots.
All inputs remain relative to this project."""
from .master import *
import hashlib,re
Q=WATCH/'checks'
Q.mkdir(exist_ok=True)
def stream(p,sz,dual=False):
 # A PTS discrepancy is fatal even if the number of decoded pictures is
 # right. Capturing native YUV luma avoids a colour-space round trip.
 meta=verify(p,5821,sz)
 assert meta.get('audio_codec')=='aac'
 if dual:
  filt='split=2[a][b];[a]crop=1920:1080:0:72,scale=256:144:flags=area,format=gray[top];[b]crop=1920:1080:0:1224,scale=256:144:flags=area,format=gray[bottom];[top][bottom]vstack,showinfo=checksum=0[out]'
 else:filt='scale=256:144:flags=area,format=gray,showinfo=checksum=0[out]'
 log=ROOT/'Session08'/(p.stem+'_clock.log')
 aa=Q/(p.stem+'_luma.tmp')
 cmd=[FF,'-v','info','-hide_banner','-nostdin','-nostats','-xerror','-y','-filter_complex_threads','2','-threads','3','-i',str(p),'-filter_complex','[0:v]'+filt,'-map','[out]','-fps_mode','passthrough','-pix_fmt','gray','-c:v','rawvideo','-threads','1','-f','rawvideo',str(aa)]
 with open(log,'w') as f:sp.run(cmd,stdout=sp.DEVNULL,stderr=f,check=True)
 msgs=log.read_text('utf8',errors='replace')
 times=np.float64(re.findall(r'\bn:\s*\d+\s+pts:\s*[-0-9]+\s+pts_time:([-0-9.e+]+)',msgs))
 assert len(times)==5821,(p,len(times))
 drift=np.max(np.abs(times-np.arange(5821)/25))
 assert drift<.001,(p,drift)
 shape=(5821,288 if dual else 144,256)
 assert aa.stat().st_size==np.prod(shape)
 print('PASS',p.name,'Decoded',len(times),'frames. max PTS difference',float(drift),'seconds',flush=True)
 return aa
def music(p):
 cmd=[FF,'-v','error','-nostdin','-xerror','-threads','2','-i',str(p),'-vn','-map','0:a:0','-ac','1','-ar','12000','-f','s16le','pipe:1']
 return np.frombuffer(sp.check_output(cmd),dtype='<i2')
def compare_audio(src,main,dual):
 out={}
 a=music(src)
 for key in (main,dual):
  b=music(key)
  n=min(len(a),len(b))
  assert 232.76<len(b)/12000<232.92
  k=[]
  for t in [2,31,65,117,156,202,218]:
   u=t*12000
   r=a[u:u+36000].astype('float32')
   v=b[u-2400:u+38400].astype('float32')
   cc=c.matchTemplate(v[None,:],r[None,:],c.TM_CCORR_NORMED)[0]
   lag=(int(cc.argmax())-2400)/12
   assert abs(lag)<=1. and cc.max()>.985,(key,t,lag,cc.max())
   k.append([t,round(lag,3),round(float(cc.max()),6)])
  out[key.name]=dict(seconds=len(b)/12000,cues=k)
  print('Music 12kHz mono',key.name,out[key.name],flush=True)
 return out
def image_stats(src,main,dual):
 refs=[]
 for path,h in [(src,144),(main,144),(dual,288)]:
  refs.append(np.memmap(path,shape=(5821,h,256),mode='r',dtype='uint8'))
 table=[]
 for n in range(5821):
  a,b,w=[d[n] for d in refs]
  out=c.absdiff(a,b)
  ma=c.absdiff(a,w[:144]);mb=c.absdiff(b,w[144:])
  now=[np.mean(z) for z in (a,b)]
  motion=[c.absdiff(z,refs[i][n-1]).mean() for i,z in enumerate((a,b))] if n else [0.,0.]
  table.append([n,*now,out.mean(),ma.mean(),mb.mean(),*motion])
 data=np.array(table)
 np.savetxt(Q/'frame_audit.csv',data,fmt='%.5f',delimiter=',',header='frame,original,render,mean_error,upper_copy,lower_copy,original_motion,render_motion',comments='')
 stats=[]
 for a,b in zip(FRAMES,FRAMES[1:]):
  block=data[a:b];stats.append([a,b-1,*np.round(block[:,3:].mean(0),4).tolist()])
  print(a,b-1,stats[-1][2:],flush=True)
 # A single swapped or delayed frame at a hard cut is very visible here.
 print('Max comparison errors',data[:,4].max(),data[:,5].max(),'frames',data[:,4].argmax(),data[:,5].argmax(),flush=True)
 assert data[:,4:6].mean()<1.6 and data[:,4:6].max()<5.0
 for r in refs:r._mmap.close()
 return stats
if __name__=='__main__':
 main=WATCH/'Remake.mp4';pair=WATCH/'Full_Comparison.mp4'
 if len(sys.argv)>1 and sys.argv[1]=='single':
  for p in [SOURCE,main]:stream(p,(1920,1080))
 elif len(sys.argv)>1 and sys.argv[1]=='compare':
  stream(pair,(1920,2304),True)
 elif len(sys.argv)>1 and sys.argv[1]=='report':
  files=[Q/(x.stem+'_luma.tmp') for x in [SOURCE,main,pair]]
  audio=compare_audio(SOURCE,main,pair)
  stats=image_stats(*files)
  (Q/'audit.json').write_text(json.dumps(dict(rate=25,decoded=5821,video_end=232.84,audio=audio,stats=stats),indent=1),encoding='utf8')
  for p in files:p.unlink()
  print('PASS',flush=True)
 else:raise RuntimeError('single | compare | report')
