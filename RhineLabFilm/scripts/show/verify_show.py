"""Check the delivery itself, including both sides of the splice. Local files only."""
import hashlib, json, wave, subprocess, os, re, csv
from pathlib import Path
import numpy as np
import cv2 as cv
from layout import *
from export import FF, RATE, FIRST, check
from proof import CHECK
from letterbox import EDGE,GAP
REVIEW=ROOT/'review/full'
REVIEW.mkdir(parents=True,exist_ok=True)
os.chdir(ROOT)
cv.setNumThreads(1)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def prepare():
    """Separate decode of both inputs, reduced directly in the luma plane."""
    CHECK.mkdir(parents=True,exist_ok=True)
    for path,stem in [(ORIGINAL,'reference'),(REMAKE,'render')]:
        entry=CHECK/f'{stem}.gray'
        signature=CHECK/f'{stem}.sha256'
        sha=digest(path)
        if (entry.exists() and entry.stat().st_size==DURATION*448*252 and
             signature.exists() and signature.read_text()==sha):continue
        print('Luma reference',stem,flush=True)
        signature.unlink(missing_ok=True)
        subprocess.run([FF,'-v','error','-nostdin','-y','-xerror','-threads','5','-i',str(path),
                   '-map','0:v:0','-filter_threads','3','-vf','scale=448:252:flags=area+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=full',
                   '-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo',str(entry)],check=True)
        assert entry.stat().st_size==DURATION*448*252
        signature.write_text(sha)
    stamp=CHECK/'views.json'
    if not (CHECK/'expected.npy').exists() or not stamp.exists() or any(
            p.stat().st_mtime_ns>stamp.stat().st_mtime_ns
            for p in (WORK, CHECK.parent/'bands', HERE/'proof.py')):
        import proof
        proof.main()

def packets(file):
    raw=subprocess.run([FF,'-hide_banner','-nostdin','-xerror','-i',str(file),'-map','0:v:0',
               '-c:v','copy','-f','framecrc','-'],check=True,capture_output=True)
    info=raw.stderr.decode('utf8',errors='replace').split('Stream mapping:')[0]
    print(info[:1450],flush=True)
    crcs=raw.stdout.decode('ascii')
    frames=[tuple(map(int,line.split(',')[1:4])) for line in crcs.splitlines() if line.startswith('0,')]
    assert '#tb 0: 1/25000' in crcs and len(frames)==DURATION*2
    dts,pts,duration=np.asarray(frames).T
    assert np.all(np.diff(dts)==1000) and np.all(duration==1000)
    err=int(np.max(np.abs(np.sort(pts)-np.arange(len(pts))*1000)))
    assert err==0
    chapters=re.findall(r'Chapter #\d+:\d+: start ([\d.]+), end ([\d.]+)',info)
    assert [(float(a),float(z)) for a,z in chapters]==[(0.,DURATION/FPS),(DURATION/FPS,2*DURATION/FPS)]
    assert 'bt709' in info and '3840x2160' in info and '25 fps' in info
    assert '48000 Hz, stereo' in info and 'Audio: aac' in info
    return dict(frame_count=len(frames),max_timestamp_error_ms=err/25,timescale=25000,
                frame_duration_ms=40,width=3840,height=2160,fps=25,
                duration_sec=2*DURATION/FPS,chapter_boundaries_s=[0.,DURATION/FPS,2*DURATION/FPS])

def sound():
    from scipy.signal import correlate
    with wave.open(str(ROOT/'assets/film/original.wav')) as track:
        assert track.getnframes()==FIRST and track.getnchannels()==2 and track.getframerate()==RATE
        base=np.frombuffer(track.readframes(FIRST),dtype='<i2').reshape((-1,2))
    raw=subprocess.check_output([FF,'-v','error','-nostdin','-xerror','-i',str(OUT),'-map','0:a:0',
                                '-t',f'{2*DURATION/FPS:.2f}','-c:a','pcm_s16le','-f','s16le','-'])
    audio=np.frombuffer(raw,dtype='<i2').reshape((-1,2))
    assert len(audio)==FIRST*2,len(audio)
    results=[]
    # Both sides of this edit are silent in the original. Check the
    # silence for a click, then include actual signal in the lag windows.
    seam_peak=int(np.abs(audio[FIRST-2*RATE:FIRST+2*RATE].astype('i4')).max())
    assert not np.any(base[-2*RATE:]) and not np.any(base[:2*RATE]) and seam_peak<3
    for a,b in [(0,FIRST),(FIRST,FIRST*2),(FIRST-10*RATE,FIRST+10*RATE)]:
        stats=np.zeros(3)
        for j in range(a,b,RATE):
            r=np.arange(j,min(j+RATE,b))%FIRST
            x=base[r].astype('f8').ravel()
            y=audio[j:j+len(r)].astype('f8').ravel()
            stats+=np.sum(x*x),np.sum(y*y),np.sum(x*y)
        match=float(stats[2]/np.sqrt(stats[0]*stats[1]))
        assert match>.998,match
        delays=[]
        for t in sorted({a,a+7*RATE,(a+b)//2-RATE,b-8*RATE,b-2*RATE}):
            x=base[np.arange(t,t+2*RATE)%FIRST,0].astype('f')
            if np.std(x)<1:continue
            y=audio[t:t+len(x),0].astype('f')
            lags=correlate(y,x,mode='full',method='fft')
            delays.append(int(lags.argmax())-len(x)+1)
        assert delays and set(delays)=={0},delays
        results.append(dict(start=a,end_exclusive=b,correlation=round(match,8),lags_samples=delays))
    return dict(rate_hz=RATE,channels=2,programme_samples_per_channel=len(audio),join_sample=FIRST,silence_peak_2s_either_side=seam_peak,tests=results)

def describe(values,off=0):
    values=np.asarray(values)
    return dict(frames=len(values),mean=round(float(np.mean(values)),4),max=round(float(np.max(values)),4),
                worst_frame=off+int(np.argmax(values)))
def pictures():
    # Independently test every window, including the title rails. A 4x4
    # area average places all borders on integer positions in this image.
    view=json.loads((CHECK/'views.json').read_text('utf8'))
    ref,film=[np.memmap(CHECK/f'{k}.gray',mode='r',dtype='u1',shape=(DURATION,252,448))
              for k in ('reference','render')]
    study=np.load(CHECK/'expected.npy',mmap_mode='r')
    x,y=EDGE//4,(CW+GAP//2)//4
    data=[]
    clean=[]
    run=[FF,'-v','error','-nostdin','-xerror','-threads','10','-i',str(OUT),'-map','0:v:0','-filter_threads','4',
         '-vf','scale=960:540:flags=area+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=full',
         '-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-']
    def mae(a,b):return cv.norm(a,b,cv.NORM_L1)/a.size
    with subprocess.Popen(run,stdout=subprocess.PIPE) as job:
        for i in range(DURATION*2):
            a=np.frombuffer(job.stdout.read(960*540),dtype=np.uint8).reshape(540,960)
            if i%500==0:print('Frame',i,flush=True)
            f=i%DURATION
            if i<DURATION:
                c=study[f]
                data.append([mae(u,v) for u,v in (
                  (a[18:270,x:x+448],ref[f]),(a[18:270,y:y+448],film[f]),
                  (a[288:,x:x+448],c[36:,:448]),(a[288:,y:y+448],c[36:,448:896]),
                  (a[:18],c[:18]),(a[270:288],c[18:36]))])
            else:
                clean.append(mae(cv.resize(a,(448,252),interpolation=cv.INTER_AREA),film[f]))
        assert not job.stdout.read(1)
        assert job.wait()==0
    labels=['original','remake','clay','camera','header','notes']
    result={k:describe(v) for k,v in zip(labels,np.array(data).T)}
    result['clean']=describe(clean,DURATION)
    with (REVIEW/'Showcase-frames.csv').open('w',newline='',encoding='utf8') as fp:
        writer=csv.writer(fp);writer.writerow(['source_frame',*labels,'clean'])
        for f in range(DURATION):writer.writerow([f,*np.round(data[f]+[clean[f]],4)])
    print(result,flush=True)
    return dict(camera_layout=view,luma_mae_8bit=result)
def stills():
    # Read the joined movie, including its 709 matrix, for the review pictures.
    for f,stem in [(1158,'FourViews'),(4100,'PhotoViews'),(5400,'CraneViews'),(7631,'ReelViews')]:
        data=subprocess.check_output([FF,'-v','error','-xerror','-nostdin','-threads','4','-ss',
                 f'{f/FPS:.2f}','-i',str(OUT),'-map','0:v:0','-frames:v','1',
                 '-vf','scale=2560:1440:flags=lanczos+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=full',
                 '-pix_fmt','bgr24','-f','rawvideo','-'])
        rgb=np.frombuffer(data,dtype='u1').reshape(1440,2560,3)
        assert cv.imwrite(str(REVIEW/(stem+'.jpg')),rgb,[cv.IMWRITE_JPEG_QUALITY,96])
    # Rebuild the local inspection page after the delivery becomes available.
    import compare
    if (REVIEW/'index.html').exists():
        compare.index((REVIEW/'Compare.mp4').is_file())
def main():
    if '--prepare' in sys.argv:prepare();return
    check(OUT,3840,2160,2*DURATION)
    result=dict(file=OUT.name,sha256=digest(OUT),bytes=OUT.stat().st_size,video=packets(OUT),audio=sound())
    print('Audio',result['audio'],flush=True)
    prepare()
    result.update(pictures())
    (REVIEW/'Showcase.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    assert all(row['max']<6 for row in result['luma_mae_8bit'].values())
    stills()
    print('OK',result['sha256'])
if __name__=='__main__':main()
