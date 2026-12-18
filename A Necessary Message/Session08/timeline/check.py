"""Read-only review of cut points and rapid lyric changes, global F500:5821.

One continuous low-priority source decode and one continuous decode of
each silent cut. No re-encoding, no writes outside Session08/timeline.
Motion and exposure are measured on downsampled video luma. Candidate
frame offsets use texture and colour in addition to luma. In held shots
the offset is intentionally inconclusive.
"""
from pathlib import Path
from collections import deque
import re,sys,os,json,csv,time,subprocess as sp
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'.tools'))
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import cv2 as c,numpy as np,imageio_ffmpeg as ff
c.setNumThreads(1)
SOURCE=ROOT/'A Necessary Message.mp4'
CUTS=ROOT/'Watch/cuts'
FIRST=500
LIMIT=5821
FPS=25
W,H=480,270
FF=ff.get_ffmpeg_exe()
# Known title or lyric events. The two short silver flashes are included
# by inspecting all frames from F4502 through F4517.
LETTER=[662,845,929,997,1018,1020,1048,1265,1389,1429,1505,1507,1560,1702,1815,1821,2016,2147,2259,2316,2685,2876,2958,2959,2972,3068,3144,3175,3436,3453,3485,3549,3668,3912,4118,4328,4376,4379,4417,4502,4518,4521,4895,5114,5297,5377,5619,5625,5697,5769,5771,5820]
def metadata(path):
 v=c.VideoCapture(str(path),c.CAP_FFMPEG,[c.CAP_PROP_N_THREADS,1])
 if not v.isOpened():raise OSError(path)
 w,h,k=[int(round(v.get(i))) for i in [c.CAP_PROP_FRAME_WIDTH,c.CAP_PROP_FRAME_HEIGHT,c.CAP_PROP_FRAME_COUNT]]
 fps=v.get(c.CAP_PROP_FPS)
 v.release()
 return w,h,k,round(fps,6)
def catalogue():
 files=[]
 for path in CUTS.glob('f*.mp4'):
  m=re.fullmatch(r'f(\d+)_(\d+)\.mp4',path.name)
  if not m:continue
  a,b=map(int,m.groups())
  if b>FIRST and a<LIMIT:files.append((a,b,path))
 files.sort()
 assert files and files[0][0]==FIRST and files[-1][1]==LIMIT
 for left,right in zip(files,files[1:]):
  assert left[1]==right[0],('gap or overlap',left[:2],right[:2])
 return files
def stream(path,reference=False):
 # Keep the native range of YUV420p in both decoders and convert only
 # Y when measuring contrast. Colour matrix changes do not affect the
 # measurement of decoded Y.
 params=[FF,'-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','1','-filter_threads','1']
 if reference:params+=['-ss',str(FIRST/FPS)]
 params+=['-i',str(path),'-map','0:v:0','-an','-sn','-dn']
 if reference:params+=['-frames:v',str(LIMIT-FIRST)]
 params+=['-vf','scale=480:270:flags=area,format=yuv420p','-fps_mode','passthrough','-threads','1','-c:v','rawvideo','-f','rawvideo','pipe:1']
 flag=getattr(sp,'BELOW_NORMAL_PRIORITY_CLASS',0)
 with sp.Popen(params,stdout=sp.PIPE,bufsize=512*1024,creationflags=flag) as pipe:
  try:
   k=W*H*3//2
   while True:
    block=pipe.stdout.read(k)
    if not block:break
    assert len(block)==k,(path,'truncated packet',len(block))
    yield np.frombuffer(block,np.uint8)
  finally:
   pipe.stdout.close()
   if pipe.poll() is None:pipe.wait(timeout=30)
  assert pipe.returncode==0,(path,pipe.returncode)
def names():
 return ['y','contrast','motion','edges','chroma_motion','white_text','warm','black','white']
def photo(packet,previous):
 y=packet[:W*H].reshape(H,W)
 # 4:2:0 chroma covers the same complete frame.
 u,v=packet[W*H:].reshape(2,H//2,W//2)
 small=c.resize(y,(W//2,H//2),interpolation=c.INTER_AREA)
 detail=c.absdiff(y,c.GaussianBlur(y,(7,7),1.35))
 hf=c.resize(detail,(W//2,H//2),interpolation=c.INTER_AREA)
 free=previous is not None
 motion=c.norm(y,previous[0],c.NORM_L1)/(W*H) if free else 0.
 chroma=(c.norm(v,previous[3],c.NORM_L1)+c.norm(u,previous[2],c.NORM_L1))/(W*H/2) if free else 0.
 strokes=(small>161)&(hf>7)&(u<147)&(v<147)
 warm=(v>156)&(u<118)&(small>71)
 mean,std=c.meanStdDev(y)
 stat=[(float(mean.ravel()[0])-16.)*255./219.,float(std.ravel()[0])*255./219.,motion*255./219.,c.mean(detail)[0],chroma,float(strokes.mean()*100.),float(warm.mean()*100.),float((small<21).mean()*100.),float((small>227).mean()*100.)]
 return (y,small,u,v,hf),stat
def loss(a,b):
 # Compare coarse structure and chroma for temporal offsets. The samples
 # use the full 16:9 image, including each moving letterbox.
 return (c.norm(a[1],b[1],c.NORM_L1)+.26*c.norm(a[2],b[2],c.NORM_L1)+.32*c.norm(a[3],b[3],c.NORM_L1)+1.45*c.norm(a[4],b[4],c.NORM_L1))/(W*H/4)
def frame_pair(a,b):
 def picture(packet):
  return c.cvtColor(packet.reshape(3*H//2,W),c.COLOR_YUV2BGR_I420)
 tile=np.hstack([picture(a),picture(b)])
 return c.imencode('.jpg',tile,[c.IMWRITE_JPEG_QUALITY,92])[1]
def summary(n,active,rows):
 index={a[0]:a for a in active}
 _,ref,render=index[n]
 costs=[loss(render,index[j][1]) if j in index else 1.e5 for j in range(n-3,n+4)]
 lag=int(np.argmin(costs))-3
 improve=costs[3]-min(costs)
 exact=c.norm(ref[0],render[0],c.NORM_L1)*255./(219.*W*H)
 rows[n]['luma_mae']=exact
 rows[n]['best_offset']=lag if improve>.04 else 0
 rows[n]['gain']=improve
 for i,v in enumerate(costs):rows[n]['match_%+d'%(i-3)]=v
def write_csv(name,values):
 with (HERE/name).open('w',encoding='utf-8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(values[0]))
  writer.writeheader()
  for row in values:
   writer.writerow({k:round(float(v),5) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
def classify(rows,k):
 p=rows[k]
 return abs(p['jump_error'])+abs(p['motion_error'])*.56+abs(p['chroma_error'])*.24
def side(rows,a):
 costs=np.array([[rows[n]['match_%+d'%j] for j in range(-3,4)] for n in a])
 mean=costs.mean(0)
 j=int(np.argmin(mean))
 g=float(mean[3]-mean[j])
 votes=int(np.sum(costs[:,j]<costs[:,3]-.055))
 offset=j-3 if g>=max(.21,mean[3]*.042) and votes>=2 else 0
 return offset,g,votes
def joins(rows,links):
 readings=[]
 for n in links:
  before=range(n-3,n);after=range(n,n+3);r=rows[n]
  left,lg,lv=side(rows,before);right,rg,rv=side(rows,after)
  span=range(n-2,n+3)
  a=max(span,key=lambda j:rows[j]['ref_motion'])
  b=max(span,key=lambda j:rows[j]['cut_motion'])
  issue=[]
  if abs(r['jump_error'])>=3.5:issue.append('brightness')
  if abs(r['motion_error'])>=3.:issue.append('motion')
  if left or right:issue.append('offset_candidate')
  if a!=b and max(rows[a]['ref_motion'],rows[b]['cut_motion'])>7. and (rows[a]['ref_motion']-rows[b]['ref_motion']>1.5 or rows[b]['cut_motion']-rows[a]['cut_motion']>1.5):issue.append('peak_timing')
  if (r['cut_motion']<.14 and r['ref_motion']>1.5) or (r['ref_motion']<.14 and r['cut_motion']>1.5):issue.append('hold')
  readings.append(dict(frame=n,seconds=n/FPS,ref_change=r['ref_motion'],cut_change=r['cut_motion'],motion_error=r['motion_error'],ref_luma_jump=r['ref_jump'],cut_luma_jump=r['cut_jump'],jump_error=r['jump_error'],ref_peak=a,cut_peak=b,lag_left=left,lag_right=right,left_gain=lg,right_gain=rg,left_votes=lv,right_votes=rv,worst_luma_mae=max(rows[j]['luma_mae'] for j in range(n-3,n+3)),strongest_nearby=max(span,key=lambda j:classify(rows,j)),review=' '.join(issue) or 'ok'))
 return readings
def plate(ids,images,name):
 tiles=[]
 for n in ids:
  if n not in images:continue
  pair=c.imdecode(images[n],c.IMREAD_COLOR)
  out=c.copyMakeBorder(pair,24,0,0,0,c.BORDER_CONSTANT,value=(26,25,23))
  for x,side,clr in [(8,'REFERENCE',(226,223,212)),(W+8,'REMAKE',(169,200,240))]:
   c.putText(out,f'{side}   F{n}    {n/FPS:.2f} s',(x,17),0,.44,clr,1,c.LINE_AA)
  tiles.append(out)
 if tiles:assert c.imwrite(str(HERE/name),np.vstack(tiles),[c.IMWRITE_JPEG_QUALITY,95])
def title_samples(rows):
 # Summary of brief events. These measures identify differences in timing;
 # unrelated lights and paper marks may also contribute to a count.
 for n in [1018,1505,1815,2685,2958,2972,3175,4376,4417,4502,4518,5377,5619,5697,5769,5771,5819]:
  p=rows[n]
  print('cue',n,*(round(p[k],3) for k in ('ref_motion','cut_motion','ref_jump','cut_jump','ref_warm','cut_warm')),flush=True)
def run():
 files=catalogue()
 links=[a for a,b,p in files[1:]]
 windows=[FIRST,LIMIT]+links+LETTER
 selected={n for t in windows for n in range(t-3,t+3) if FIRST<=n<LIMIT}
 selected.update(range(4501,4519))
 keep=set(selected)
 st=time.monotonic()
 size=metadata(SOURCE)
 print('source',size,'cuts',len(files),'nodes',len(links),flush=True)
 assert size[0:2]==(1920,1080) and size[2]>=LIMIT and size[3]==FPS
 source=stream(SOURCE,True)
 prev1=prev2=None
 rows={};catalog=[];images={};active=deque(maxlen=7)
 for a,b,path in files:
  w,h,k,fps=metadata(path)
  snapshot=path.stat()
  count=0
  for block in stream(path):
   n=a+count;count+=1
   if n>=b:continue
   orig=next(source)
   ref,q1=photo(orig,prev1)
   cut,q2=photo(block,prev2)
   p={'frame':n,'seconds':n/FPS}
   for i,name in enumerate(names()):
    p['ref_'+name]=q1[i];p['cut_'+name]=q2[i]
   p['ref_jump']=q1[0]-rows[n-1]['ref_y'] if n>FIRST else 0.
   p['cut_jump']=q2[0]-rows[n-1]['cut_y'] if n>FIRST else 0.
   p['jump_error']=p['cut_jump']-p['ref_jump']
   p['motion_error']=q2[2]-q1[2]
   p['chroma_error']=q2[4]-q1[4]
   p['zone']='join' if any(t-3<=n<t+3 for t in links) else ('lyric' if n in selected else 'context')
   rows[n]=p
   active.append((n,ref,cut))
   if n>=FIRST+3:summary(n-3,active,rows)
   if n in keep:images[n]=frame_pair(orig,block)
   prev1,prev2=ref,cut
  verdict='ok' if count==k==b-a and w==1920 and h==1080 and fps==FPS and path.stat().st_mtime_ns==snapshot.st_mtime_ns else 'inspect'
  catalog.append(dict(file=path.name,start=a,stop=b,width=w,height=h,fps=fps,expected=b-a,declared=k,decoded=count,status=verdict))
  print(path.name,count,b-a,fps,verdict,round(time.monotonic()-st,1),flush=True)
  if count<b-a:
   write_csv('lengths.csv',catalog)
   raise RuntimeError(('short clip',path.name,count,b-a))
 assert next(source,None) is None
 for n in range(LIMIT-3,LIMIT):summary(n,active,rows)
 check=joins(rows,links)
 title_samples(rows)
 # Keep per-frame numbers only near joins, selected typography events
 # and a few large disagreements within shots.
 strongest=sorted(rows,key=lambda n:classify(rows,n),reverse=True)[:16]
 important={n for n,r in rows.items() if abs(r['jump_error'])>3.5 or (r['ref_motion']>2.5 and r['cut_motion']<.1) or (r['cut_motion']>2.5 and r['ref_motion']<.1)}
 samples=selected.union(strongest,important)
 write_csv('lengths.csv',catalog)
 write_csv('joins.csv',check)
 write_csv('samples.csv',[rows[n] for n in sorted(samples)])
 for p in check:
  if p['review']!='ok':print('CHECK',p,flush=True)
 print('Interior exposure or hold',len(important),sorted(important)[:32],flush=True)
 print('Strongest',[(n,round(rows[n]['jump_error'],2),round(rows[n]['motion_error'],2)) for n in strongest],flush=True)
 ranked=sorted(links,key=lambda n:classify(rows,n),reverse=True)
 for index in range(2):
  ids=ranked[index*2:index*2+2]
  plate([m for n in ids for m in (n-1,n,n+1)],images,'joins_%d.jpg'%(1+index))
 plate([1017,1018,1019,1020,2958,2959],images,'lyrics.jpg')
 plate([4376,4379,4417,4502,4517,4518],images,'flashes.jpg')
 print('Done',len(rows),'paired exposures',len(selected),'sample frames',len(check),'joins',round(time.monotonic()-st,1),'seconds',flush=True)
if __name__=='__main__':run()
