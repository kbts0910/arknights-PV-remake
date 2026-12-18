"""Read the exported files from disk. No proxy, source or QA result feeds the render."""
import os,sys,subprocess,json,hashlib,csv,argparse
from pathlib import Path
import cv2 as cv, numpy as np, imageio_ffmpeg
from timeline import ROOT,DURATION,FPS,CUES,shot_at
os.chdir(ROOT)
PATH=Path("review/full")
CACHE=Path("cache/inspection")
SRC=Path('reference/source.mp4')
MOV=Path('renders/Visit-Full.mp4')
for folder in [PATH,CACHE]:folder.mkdir(exist_ok=True,parents=True)
cv.setNumThreads(1)
probes=[
 (330,338,1215,530,15,18,333),(330,338,1232,530,15,18,334),
 (440,486,1151,545,3,4,445),(440,486,1156,545,3,4,450),
 (440,486,1160,545,4,4,455),(770,777,1188,516,17,20,773),
 (765,777,1266,516,10,20,776),(857,868,1404,505,5,15,867),
 (893,903,1566,503,13,18,903)]
def digest(path):
    with path.open("rb") as r:return hashlib.file_digest(r,"sha256").hexdigest()

def decode(file,name,force=False):
    stamp=CACHE/(name+'.json')
    checksum=digest(file)
    tiny=CACHE/(name+'.npy')
    title=CACHE/(name+'-text.npy')
    if not force and all(p.exists() for p in (stamp,tiny,title)):
        record=json.loads(stamp.read_text('utf8'))
        if record['sha256']==checksum:return record
    stamp.unlink(missing_ok=True)
    v=cv.VideoCapture(str(file))
    w,h,fps,n=[v.get(k) for k in (3,4,5,7)]
    assert (w,h,fps,n)==(1920,1080,FPS,DURATION),(file,w,h,fps,n)
    proxy=np.lib.format.open_memmap(tiny,'w+',np.uint8,(DURATION,270,480,3))
    text=np.lib.format.open_memmap(title,'w+',np.uint8,(DURATION,48,1220))
    times=[]
    on=[[] for _ in probes]
    for f in range(DURATION):
        ok,a=v.read()
        assert ok and a.shape==(1080,1920,3),(file,f)
        times.append(v.get(cv.CAP_PROP_POS_MSEC))
        proxy[f]=cv.resize(a,(480,270),interpolation=cv.INTER_AREA)
        text[f]=cv.cvtColor(a[1010:1058,350:1570],cv.COLOR_BGR2GRAY)
        if 330<=f<=903:
            for i,(start,end,x,y,ww,hh,_) in enumerate(probes):
                if start<=f<=end and (a[y:y+hh,x:x+ww,1]<80).sum()>=max(1,ww*hh*.065):on[i].append(f)
        if f%1000==0:print(name,f,flush=True)
    assert not v.read()[0]
    v.release()
    error=float(np.max(abs(np.asarray(times)-np.arange(DURATION)*1000/FPS)))
    result=dict(path=str(file),sha256=checksum,width=int(w),height=int(h),fps=fps,frames=len(times),
                first_ms=times[0],last_ms=times[-1],duration=len(times)/fps,max_timestamp_error_ms=round(error,7),typing=on)
    proxy.flush()
    text.flush()
    print(name,'PTS',error,'ms',flush=True)
    stamp.write_text(json.dumps(result,indent=2),'utf8')
    return result
def audio():
    # Compare only the video programme interval. The original container
    # also has a few trailing audio samples past the last frame.
    def read(file,copy=False):
        cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(file),'-map','0:a:0','-vn','-t',str(DURATION/FPS)]
        if copy:args=['-c:a','copy','-f','adts']
        else:args=['-c:a','pcm_s16le','-ar','48000','-ac','2','-f','s16le']
        return subprocess.check_output([*cmd,*args,'-'])
    a,b=[read(file) for file in [SRC,MOV]]
    hashes=[hashlib.sha256(read(file,True)).hexdigest() for file in (SRC,MOV)]
    q=dict(channels=2,sample_rate=48000,samples_per_channel=[len(x)//4 for x in (a,b)],
           aac_sha256=hashes,aac_packets_match=hashes[0]==hashes[1],
           pcm_match=a==b,pcm_sha256=[hashlib.sha256(x).hexdigest() for x in (a,b)])
    if a==b:
        q.update(shift_samples=0)
    else:
        import scipy.signal
        u,v=[np.frombuffer(m,'<i2')[::2].astype('float32')[48000:48000*18] for m in (a,b)]
        q.update(shift_samples=int(scipy.signal.correlate(v,u).argmax()-len(u)+1))
    return q

def load(name):
    return np.load(CACHE/(name+'.npy'),mmap_mode='r')

def subtitle_data():
    start=json.loads(Path("assets/captions.json").read_text("utf8"))
    assert start[-1][-1]==CUES[0][-1] and start[-1][1]+1==CUES[0][0]
    start[-1][1]=CUES[0][1]
    return start+[(a,z,t) for a,z,k,t in CUES[1:]]

def exposed_type():
    # These lines leave the normal baseline as the magnetic field slips.
    # A compact area of white type in the lower gate is still observable.
    targets=(7432,7433,7434,7439,7445,7446,7447,7448,7449,7450,7451,7655,7656,7657)
    out={}
    for file,key in ((SRC,'source'),(MOV,'film')):
        v=cv.VideoCapture(str(file))
        records={}
        for f in targets:
            if f in (7432,7655):v.set(1,f)
            while int(v.get(1))<f:v.grab()
            ok,a=v.read()
            assert ok
            y,x=np.where(a[1006:,703:1280,1]>100)
            box=[int(x.min()+703),int(y.min()+1006),int(x.max()+704),int(y.max()+1007)] if len(x)>60 else None
            records[f]=dict(bright_pixels=len(x),bounds=box)
        v.release()
        out[key]=records
    return out

def examine_text(moving):
    def edges(a):
        y=a.astype(np.float32)
        return y-cv.GaussianBlur(y,(0,0),1.48)
    src,out=load('source-text'),load('film-text')
    result=[]
    for a,z,t in subtitle_data():
        # Probe only the span belonging to this caption. The gate extends
        # beyond both cue boundaries so a 1-frame offset is detectable.
        m=(a+z)//2
        w=min(595,len(t)*18+38)
        region=np.s_[:,610-w:610+w]
        source=edges(src[m][region])
        same=edges(out[m][region])
        mask=(np.abs(source)>8)|(np.abs(same)>8)
        mid=float(np.sum(same*source)/(np.linalg.norm(source)*np.linalg.norm(same)+1e-4))
        record=dict(text=t,start=a,end=z,midframe_edge_correlation=round(mid,4))
        for name,arr,ref in [('source',src,source),('film',out,same)]:
            r=ref[mask]
            norm=max(1.,float(r@r))
            def match(i):
                v=edges(arr[i][region])[mask]
                return (v@r)/max(1.,float(np.sqrt(norm*(v@v))))
            signal=np.asarray([match(i) for i in range(a-4,z+5)])
            # A repeated first half (e.g. 海顿制药) can produce a response
            # slightly above 0.5 on the following line. Demand a full match.
            test=signal>.68
            for j,f in enumerate(range(a-4,z+5)):
                if f in (7433,7446,7447,7448,7449,7450,7656):
                    test[j]=moving[name][f]['bright_pixels']>1100
            active=np.flatnonzero(test)+a-4
            record[name]=[int(active[0]),int(active[-1]),len(active)]
            record[name+'_boundary']=[round(float(v),3) for v in signal[[3,4,-5,-4]]]
        record['expected']=[a,z,z-a+1-int(a==7446)]
        result.append(record)
    return result

def pictures():
    src,out=load('source'),load('film')
    data=[]
    for f in range(DURATION):
        a,b=src[f],out[f]
        m,n=[cv.cvtColor(v,cv.COLOR_BGR2GRAY) for v in (a,b)]
        d=cv.absdiff(a,b)
        if not f:p,q=m,n
        data.append([*cv.mean(d)[:3],cv.mean(cv.absdiff(m,n))[0],cv.mean(cv.absdiff(m,p))[0],
                     cv.mean(cv.absdiff(n,q))[0],cv.mean(m)[0],cv.mean(n)[0]])
        p,q=m,n
    data=np.array(data)
    labels='b_mae g_mae r_mae y_mae source_motion film_motion source_luma film_luma'.split()
    with (PATH/'frames.csv').open('w',encoding='utf8',newline='') as h:
        table=csv.writer(h)
        table.writerow(['frame','seconds','camera',*labels])
        for f,row in enumerate(data):
            table.writerow([f,round(f/FPS,2),'+'.join(shot_at(f)),*np.round(row,4)])
    from encode import FILM
    sections={}
    for name,(a,z) in FILM.items():
        sample=data[a:z]
        sections[name]=dict(first=a,last=z-1,average=dict(zip(labels,np.round(sample.mean(axis=0),3))),
                            peak_mae_frame=int(a+sample[:,3].argmax()),peak_mae=round(float(sample[:,3].max()),3))
    return dict(analysis_size=[480,270],luma_mae=round(float(data[:,3].mean()),4),
                rgb_mae=round(float(data[:,:3].mean()),4),sections=sections)

def verify(force=False):
    source,film=[decode(file,name,force) for file,name in [(SRC,'source'),(MOV,'film')]]
    music=audio()
    print('Audio',music,flush=True)
    moving=exposed_type()
    texts=examine_text(moving)
    for t in texts:
        if t['film']!=t['source'] or t['film'][:2]!=[t['start'],t['end']]:print('Check',t,flush=True)
    probes_ok=source['typing']==film['typing'] and all(x and x[0]==p[-1] for x,p in zip(film['typing'],probes))
    from continuity import flashes
    continuity=flashes(load('source'),load('film'))
    detail=dict(reference=source,film=film,audio=music,typing_pass=probes_ok,cues=texts,damaged_fields=moving,
                continuity=continuity,
                text_count=len(texts),exact_window_count=sum(t['source']==t['film']==t['expected'] for t in texts),
                same_detection_count=sum(t['source']==t['film'] for t in texts),comparison=pictures())
    (PATH/'Metrics.json').write_text(json.dumps(detail,ensure_ascii=False,indent=2),'utf8')
    print('Verification',probes_ok,detail['text_count'],detail['exact_window_count'],detail['same_detection_count'],detail['comparison']['luma_mae'])
    assert source['max_timestamp_error_ms']<.01 and film['max_timestamp_error_ms']<.01
    assert music['pcm_match'] and len(set(music['samples_per_channel']+[DURATION*48000//FPS]))==1
    assert probes_ok
if __name__=='__main__':
    verify('--force' in sys.argv)
