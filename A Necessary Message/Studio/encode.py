"""Render 25 fps camera exposures and deliver an uninterrupted edit with one audio clock."""
from .edit import *
import imageio_ffmpeg as ff, subprocess as sp, json
FF=ff.get_ffmpeg_exe()
def runner(*args):
 return sp.run([FF,'-hide_banner','-v','error','-nostdin','-y',*map(str,args)],cwd=ROOT,check=True)
def options(crf='13',preset='fast',threads='5'):
 return ['-c:v','libx264','-threads',threads,'-preset',preset,'-crf',crf,'-g','50','-keyint_min','1','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
def working(path):return path.with_name(path.stem+'.work.mp4')
def part(start,stop):
 return CUTS/('f%04d_%04d.mp4'%(start,stop))
def verify(path,count,shape=(1920,1080),deep=False):
 meta=next(ff.read_frames(str(path)))
 assert tuple(meta['size'])==shape and abs(meta['fps']-25)<.0001,(path,meta)
 v=c.VideoCapture(str(path));assert v.isOpened(),path
 length=int(v.get(c.CAP_PROP_FRAME_COUNT))
 assert length==count,(path,length,count)
 if deep:
  runner('-xerror','-i',path,'-map','0','-f','null','-')
 else:
  for t in sorted(set([0,max(0,count-2),count-1])):
   v.set(c.CAP_PROP_POS_FRAMES,t)
   ok,im=v.read();assert ok,(path,t)
 v.release()
 print(path.name,count,shape,round(path.stat().st_size/2**20,1),'MiB',meta['duration'],flush=True)
 return meta
def cut(start,stop,path=None,render=image):
 path=path or part(start,stop);tmp=working(path)
 cmd=[FF,'-v','error','-y','-f','rawvideo','-s','1920x1080','-pixel_format','bgr24','-framerate','25','-i','pipe:0','-filter_threads','3','-vf','scale=out_color_matrix=bt709,format=yuv420p',*options(),'-an','-movflags','+faststart',str(tmp)]
 enc=sp.Popen(cmd,stdin=sp.PIPE)
 last=time.monotonic()
 profile=[]
 try:
  for n in range(start,stop):
   im=render(n)
   assert im.dtype==np.uint8 and im.shape==(1080,1920,3)
   enc.stdin.write(memoryview(np.ascontiguousarray(im)))
   a,b=aperture(n)
   l=c.cvtColor(im[a:b:3,::3],c.COLOR_BGR2GRAY)
   profile.append((n,float(l.mean()),float(l.std())))
   if (n-start)%20==0 or n==stop-1:
    elapsed=time.monotonic()-last
    print(f'{n}   {n-start+1}/{stop-start}   {elapsed:.2f}s',flush=True)
 finally:
  enc.stdin.close()
  code=enc.wait()
 if code:raise RuntimeError(f'encoder failed {code}')
 verify(tmp,stop-start)
 tmp.replace(path)
 np.savetxt(path.with_suffix('.csv'),profile,fmt='%d,%.5f,%.5f',header='frame,mean_luma,std_luma')
def addaudio(parts,out,start=0):
 # Parts are video-only or have their own audio. Always use the original local music as a common time base.
 logs=['ffconcat version 1.0']
 stop=start
 for path,a,b in parts:
  assert stop==a,(stop,path)
  verify(path,b-a)
  logs+=["file '"+os.path.relpath(path,out.parent).replace(os.sep,'/')+"'",'duration %.8f'%((b-a)/25)]
  stop=b
 listing=out.with_suffix('.ffconcat')
 listing.write_text('\n'.join(logs)+'\n',encoding='utf-8')
 tmp=working(out)
 length=(stop-start)/25
 runner('-f','concat','-safe','0','-i',listing,'-ss',str(start/25),'-t',str(length),'-i',SOURCE,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-af','aresample=48000:async=1:first_pts=0','-t',str(length),'-movflags','+faststart',tmp)
 data=verify(tmp,stop-start)
 assert data['audio_codec']=='aac'
 tmp.replace(out)
def clock(n):return '%02d:%02d:%02d'%(n//1500,(n//25)%60,n%25)
def compare(video,out,start,end,tag='08',folder=CUTS):
 from PIL import Image,ImageDraw,ImageFont
 fonts='C:/Windows/Fonts/'
 m=ImageFont.truetype(fonts+'msyh.ttc',28)
 t=ImageFont.truetype(fonts+'consola.ttf',24)
 bands=[]
 for i,title in enumerate(['原片    /    ORIGINAL','复刻    /    REMAKE   '+tag]):
  im=Image.new('RGB',(1920,72),(22,25,28))
  d=ImageDraw.Draw(im)
  d.rectangle((42,21,47,50),fill=('#97acb9' if i==0 else '#bd6266'))
  d.text((71,34),title,font=m,anchor='lm',fill='#f2f4f5')
  d.text((1875,34),'A Necessary Message     /     '+clock(start)+' — '+clock(end)+'     ·     25 FPS',font=t,anchor='rm',fill='#bfc6cc')
  f=folder/f'band{start}_{end}_{i}.png';im.save(f);bands.append(f)
 tmp=working(out)
 count=end-start
 stack=f'[0:v]trim=end_frame={count},setsar=1,settb=1/25,setpts=N[ref];[1:v]trim=end_frame={count},setsar=1,settb=1/25,setpts=N[rem];[2:v]format=yuv420p,setsar=1,settb=1/25,setpts=N[a];[3:v]format=yuv420p,setsar=1,settb=1/25,setpts=N[b];[a][ref][b][rem]vstack=inputs=4,settb=1/25,setpts=N[v]'
 runner('-filter_complex_threads','3','-ss',str(start/25),'-t',str(count/25),'-threads','3','-i',SOURCE,'-threads','3','-i',video,'-threads','1','-i',bands[0],'-threads','1','-i',bands[1],'-filter_complex',stack,'-map','[v]','-map','1:a:0','-c:a','copy','-r','25','-frames:v',count,*options('15','veryfast'),'-t',count/25,'-movflags','+faststart',tmp)
 verify(tmp,count,(1920,2304))
 tmp.replace(out)
def assemble(times):
 parts=[(part(a,b),a,b) for a,b in zip(times,times[1:])]
 out=WATCH/f'Movement_{times[0]:04d}_{times[-1]:04d}.mp4'
 addaudio(parts,out,times[0])
 return out
if __name__=='__main__':
 mode=sys.argv[1]
 times=list(map(int,sys.argv[2:]))
 if mode=='cut':
  for a,b in zip(times,times[1:]):cut(a,b)
 elif mode=='part':assemble(times)
 elif mode=='pair':
  path=assemble(times)
  compare(path,WATCH/('Compare_'+path.name),times[0],times[-1])
 elif mode=='join':
  assert times[0]==500
  all_parts=[(ROOT/'S01/Snowfield_01.mp4',0,500)]+[(part(a,b),a,b) for a,b in zip(times,times[1:])]
  addaudio(all_parts,WATCH/'Remake.mp4')
 elif mode=='review':
  compare(WATCH/'Remake.mp4',WATCH/'Full_Comparison.mp4',0,times[0])
 else:raise ValueError(mode)
