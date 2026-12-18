"""Compose the local four-window study and the clean, unlabelled second reel."""
import subprocess,os,argparse,wave
import imageio_ffmpeg
from layout import *
FF=imageio_ffmpeg.get_ffmpeg_exe()
os.chdir(ROOT)
CACHE.mkdir(parents=True,exist_ok=True)
PART1=CACHE/'compare-4k.mp4';PART2=CACHE/'clean-4k.mp4'
RATE=48000
FIRST=DURATION*RATE//FPS
def run(args):
    cmd=[FF,'-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)]
    print('FFmpeg',*cmd[5:],flush=True)
    subprocess.run(cmd,check=True)
def encode_args(opt,n):
    return ['-an','-frames:v',n,'-pix_fmt','yuv420p','-r',FPS,'-fps_mode','cfr','-map_metadata','-1',
            '-video_track_timescale',25000,'-c:v','libx264','-profile:v','high',
            '-preset',opt.preset,'-threads',opt.threads,'-crf',opt.crf,
            '-g',100,'-keyint_min',12,'-maxrate','70M','-bufsize','96M',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
            '-progress','pipe:1','-stats_period',12]
def check(file,w,h,n):
    import cv2 as cv
    v=cv.VideoCapture(str(file))
    meta=[round(v.get(k),3) for k in (3,4,5,7)]
    assert meta==[w,h,FPS,n],(file,meta,n)
    for f in (0,n-1):
        v.set(1,f)
        ok,img=v.read()
        if not ok:raise ValueError((file,f))
    v.release()
def upscale(opt):
    # The source and the native recreation are both 1080p. Part two is
    # resized once in YUV, with the same matrix and range throughout.
    temp=PART2.with_suffix('.working.mp4')
    run(['-filter_threads',4,'-threads',4,'-i',REMAKE,'-map','0:v:0',
         '-vf','scale=3840:2160:flags=spline+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
         *encode_args(opt,DURATION),temp])
    check(temp,3840,2160,DURATION);temp.replace(PART2)
    print('CLEAN',PART2,PART2.stat().st_size,flush=True)
def comparison(opt,start=0,length=DURATION):
    # Bound the lifetime of the 4K framesync graph. Some FFmpeg builds
    # read ahead aggressively on one of the four input queues.
    if start<0 or length<1 or start+length>DURATION:raise ValueError((start,length))
    if (start,length)!=(0,DURATION):
        return window(opt,start,length,CACHE/f'sample-{start}.mp4')
    segments=[]
    for a in range(0,DURATION,500):
        size=min(500,DURATION-a)
        part=CACHE/f'study-{a:04d}.mp4'
        if opt.resume and part.is_file():check(part,3840,2160,size)
        else:window(opt,a,size,part)
        segments.append(f'file {part.name}\nduration {size/FPS:.2f}\n')
    playlist=CACHE/'study.ffconcat'
    playlist.write_text('ffconcat version 1.0\n'+''.join(segments),'utf8')
    tmp=PART1.with_suffix('.working.mp4')
    run(['-f','concat','-safe','1','-i',playlist,'-map','0:v:0','-an','-c:v','copy',
         '-video_track_timescale',25000,tmp])
    check(tmp,3840,2160,DURATION);tmp.replace(PART1)
    print('PANELS',PART1,PART1.stat().st_size,flush=True)
def window(opt,start,length,dest):
    from letterbox import INK,EDGE,GAP,RAILS
    tmp=dest.with_suffix('.working.mp4')
    args=['-filter_complex_threads',6]
    for src in (ORIGINAL,REMAKE):
        args.extend(['-threads',3,'-ss',f'{start/FPS:.2f}','-t',f'{length/FPS:.2f}','-i',src])
    for folder,ext in [(WORK,'jpg'),(RAILS,'png')]:
        args.extend(['-framerate',FPS,'-threads',3,'-start_number',start,'-start_number_range',1,'-t',f'{length/FPS:.2f}','-i',folder/('%04d.'+ext)])
    filters=[]
    def part(u,v,s):filters.append(f'[{u}]{s}[{v}]')
    def pad(p):
        return f'pad=1920:{PH}:{p}:0:color=0x{INK[1:]}'
    count=f'trim=end_frame={length},settb=1/25,setpts=N,setsar=1'
    for i,edge in enumerate((EDGE,GAP//2)):
        # Both picture tracks are already limited-range BT.709.
        part(f'{i}:v',f'cam{i}',f'{count},scale={PW}:{PH}:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p,'+pad(edge))
    part('2:v','c][d',count+',scale=iw:ih:flags=bicubic+accurate_rnd:in_color_matrix=bt601:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p,split=2')
    part('3:v','e][f',count+',scale=iw:ih:flags=bicubic+accurate_rnd:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p,split=2')
    part('e','top',f'crop=3840:{BAND}:0:0')
    part('f','mid',f'crop=3840:{BAND}:0:{BAND}')
    part('c','cam2',f'crop={PW}:{PH}:0:0,'+pad(EDGE))
    part('d','cam3',f'crop={PW}:{PH}:{PW}:0,'+pad(GAP//2))
    part('cam0][cam1','upper','hstack=inputs=2:shortest=1')
    part('cam2][cam3','lower','hstack=inputs=2:shortest=1')
    part('top][upper][mid][lower','v','vstack=inputs=4:shortest=1,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    args+=['-filter_complex',';'.join(filters),'-map','[v]',*encode_args(opt,length),tmp]
    run(args)
    check(tmp,3840,2160,length);tmp.replace(dest)
    print('PANELS',dest,dest.stat().st_size,flush=True)
def join():
    for p in (PART1,PART2):check(p,3840,2160,DURATION)
    manifest=CACHE/'distribution.ffconcat'
    manifest.write_text('ffconcat version 1.0\n'+''.join(f'file {p.name}\nduration {DURATION/FPS:.2f}\n' for p in (PART1,PART2)),'utf8')
    # 318.76 s is not an integral number of AAC packets. Join the two
    # decoded takes at a sample boundary, then make one new audio stream.
    wav=ROOT/'assets/film/original.wav'
    with wave.open(str(wav)) as audio:
        assert audio.getnframes()==FIRST and audio.getframerate()==RATE and audio.getnchannels()==2
    mix=f'[1:a]atrim=end_sample={FIRST},asetpts=PTS-STARTPTS,asplit=2[a][b];[a][b]concat=n=2:v=0:a=1,asetpts=N/SR/TB[mix]'
    chapters=CACHE/'chapters.ffmeta'
    title='《明日方舟》特别映像「莱茵生命：访问」 | Blender 复刻与原片对照'
    chapters.write_text(';FFMETADATA1\ntitle='+title+'\ncomment=Blender 4.5.9. Breakdown and recreation. Reference and original soundtrack from the supplied official animation. AI-assisted portrait redraws.\n'+
        ''.join(f'[CHAPTER]\nTIMEBASE=1/25\nSTART={i*DURATION}\nEND={(i+1)*DURATION}\ntitle={label}\n' for i,label in enumerate(['四窗同步对照','Blender 完整复刻'])),'utf8')
    tmp=CACHE/'Visit-Bilibili.working.mp4'
    run(['-f','concat','-safe','1','-i',manifest,'-i',wav,'-f','ffmetadata','-i',chapters,
         '-filter_complex',mix,'-map','0:v:0','-map','[mix]','-map_metadata','2','-map_chapters','2',
         '-c:v','copy','-c:a','aac','-b:a','320k','-ar',48000,'-ac',2,
         '-video_track_timescale',25000,'-movflags','+faststart',tmp])
    check(tmp,3840,2160,DURATION*2);tmp.replace(OUT)
    print('SHOW',OUT,OUT.stat().st_size,flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['clean','comparison','join','all'])
    p.add_argument('--preset',default='fast')
    p.add_argument('--crf',default=15,type=float)
    p.add_argument('--threads',default=12,type=int)
    p.add_argument('--resume',action='store_true',help='Keep completed panels only when continuing the same export')
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--length',type=int,default=DURATION)
    opt=p.parse_args()
    if opt.stage in ('clean','all'):upscale(opt)
    if opt.stage in ('comparison','all'):comparison(opt,opt.start,opt.length)
    if opt.stage in ('join','all'):join()
if __name__=='__main__':main()
