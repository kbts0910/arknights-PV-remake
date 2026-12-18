"""Encode each cut from the current renders. Concatenate without generational loss."""
import subprocess,os,sys,time,argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import imageio_ffmpeg,cv2
from timeline import ROOT,DURATION,FPS
from grade import combine
os.chdir(ROOT)
ff=imageio_ffmpeg.get_ffmpeg_exe()
BLOCKS={'preface':0,'visit':169,'array':673,'reels':1025,'corridor':1310,'directory':1489,
        'kristen':1818,'structure':2360,'energy':3026,'originium':3636,'ecology':4187,
        'expedition':4700,'approach':5176,'bound':5397,'emblem':5922,'interface':6140,
        'infusion':6636,'pills':6788,'cells':6886,'incident':7017,'transfer':7439,'warning':7663,'outro':7834}
FILM={k:(a,z) for (k,a),z in zip(BLOCKS.items(),[*list(BLOCKS.values())[1:],DURATION])}
dest=ROOT/'cache/master'
dest.mkdir(exist_ok=True,parents=True)
output=ROOT/'renders/Visit-Full.mp4'

def check(path,n):
    cap=cv2.VideoCapture(str(path))
    valid=(cap.get(3),cap.get(4),cap.get(5),cap.get(7))==(1920,1080,25,n)
    cap.release()
    return valid

def write(k,a,z,workers,crf,preset):
    path=dest/(k+'.partial.mp4')
    cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24',
         '-video_size','1920x1080','-framerate','25','-i','pipe:0','-an',
         '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-color_range','tv','-c:v','libx264','-threads','12','-preset',preset,
         '-crf',str(crf),'-profile:v','high','-g','100','-video_track_timescale','25000',
         '-pix_fmt','yuv420p',str(path)]
    start=time.monotonic()
    print('BEGIN',k,a,z,flush=True)
    with ThreadPoolExecutor(max_workers=workers) as pool,subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        queue=deque()
        try:
            for i in range(a,z+workers*2):
                if i<z:queue.append(pool.submit(combine,i))
                if i-a>=workers*2:
                    img=queue.popleft().result()
                    enc.stdin.write(img.data)
                    if (i-a-workers*2+1)%200==0:
                        print('FRAME',i-workers*2,round((i-a-workers*2+1)/(time.monotonic()-start),2),'fps',flush=True)
        finally:
            enc.stdin.close()
        if enc.wait():raise RuntimeError(f'Encoder failed on {k}')
    assert check(path,z-a),k
    path.replace(dest/(k+'.mp4'))
    print('END',k,round(time.monotonic()-start,2),flush=True)

def mux(silent=False):
    output.parent.mkdir(exist_ok=True,parents=True)
    wav=ROOT/'assets/film/original.m4a'
    if not silent and not wav.is_file():
        from audio_track import audio
        audio()
    edit=dest/'edit.ffconcat'
    with edit.open('w',encoding='utf8',newline='\n') as t:
        t.write('ffconcat version 1.0\n')
        for k,(a,z) in FILM.items():
            assert check(dest/(k+'.mp4'),z-a),k
            t.write(f'file {k}.mp4\nduration {(z-a)/FPS:.2f}\n')
    final=output.with_name('Visit-Silent.mp4') if silent else output
    tmp=dest/(final.stem+'.partial.mp4')
    streams=['-map','0:v:0','-an'] if silent else ['-i',str(wav),'-map','0:v:0','-map','1:a:0']
    cmd=[ff,'-v','error','-y','-f','concat','-safe','1','-i',str(edit),
         *streams,'-c','copy','-t',f'{DURATION/FPS:.2f}',
         '-video_track_timescale','25000','-movflags','+faststart',
         '-metadata','title=莱茵生命：访问  •  Blender 重建',
         '-metadata','comment=Silent study | Blender 4.5.9' if silent else 'comment=Local study | Blender 4.5.9 | Original AAC audio from user-supplied reference/source.mp4, stream 0:a:0',
         str(tmp)]
    subprocess.run(cmd,check=True)
    assert check(tmp,DURATION)
    tmp.replace(final)
    print('FILM',str(final),final.stat().st_size,flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--resume',action='store_true')
    p.add_argument('--blocks',default=','.join(FILM),help='Finishing blocks to rerun, comma separated.')
    p.add_argument('--preset',default='fast')
    p.add_argument('--crf',type=int,default=13)
    p.add_argument('--workers',type=int,default=6)
    p.add_argument('--no-mux',action='store_true')
    p.add_argument('--mux-only',action='store_true')
    p.add_argument('--silent',action='store_true')
    opt=p.parse_args()
    if not opt.mux_only:
        for k in opt.blocks.split(','):
            a,z=FILM[k]
            if opt.resume and (dest/(k+'.mp4')).exists() and check(dest/(k+'.mp4'),z-a):continue
            write(k,a,z,opt.workers,opt.crf,opt.preset)
    if not opt.no_mux:mux(opt.silent)

if __name__=='__main__':main()
