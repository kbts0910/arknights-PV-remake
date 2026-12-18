from pathlib import Path
import json, subprocess, urllib.request, urllib.parse, shutil, time, os
import imageio_ffmpeg
os.chdir(Path(__file__).resolve().parent)
manifest=Path('playurl.json')
output=Path('A Necessary Message.mp4')
if output.exists(): raise SystemExit('Output exists.')
if not manifest.exists():
    os.startfile('microsoft-edge:https://api.bilibili.com/x/player/playurl?bvid=BV16fsf6PEBH&cid=43150213385&qn=112&fnval=4048&fourk=1')
    print('In Edge press Ctrl+S and save as',manifest.resolve(),flush=True)
    for _ in range(600):
        if manifest.exists(): break
        time.sleep(1)
    else: raise SystemExit('No playurl.json found.')
a=json.loads(manifest.read_text(encoding='utf-8-sig'))
if a.get('code')!=0: raise SystemExit('Bilibili error: '+str(a.get('code')))
d=a['data']
if abs(d['timelength']-232853)>1000: raise SystemExit('Unexpected duration')
dash=d['dash']
videos=[v for v in dash['video'] if v['id']==112 and v['height']==1080]
if not videos: raise SystemExit('No 1080P high bitrate. Available IDs: '+str(sorted(set(v['id'] for v in dash['video']))))
video=max(videos,key=lambda v:v['bandwidth'])
audio=max(dash['audio'],key=lambda v:v['bandwidth'])
def fetch(track,name):
    for url in [track['baseUrl']]+(track.get('backupUrl') or []):
        p=urllib.parse.urlsplit(url)
        if p.scheme!='https' or not (p.hostname or '').endswith(('.bilivideo.com','.bilivideo.cn','.mountaintoys.cn','.bilibili.com')) or '43150213385-' not in p.path: continue
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.bilibili.com/video/BV16fsf6PEBH/'})
            with urllib.request.urlopen(req,timeout=40) as r,open(name,'wb') as f:
                shutil.copyfileobj(r,f)
                if f.tell()==int(r.headers.get('Content-Length',-1)): return
        except OSError: pass
    raise SystemExit('Download failed: '+name)
print('Downloading',video['height'],video['codecs'],flush=True)
fetch(video,'ep-video.m4s')
fetch(audio,'ep-audio.m4s')
tmp=Path('ep-check.mp4')
def run(*args): subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-nostdin',*args],check=True)
run('-y','-i','ep-video.m4s','-i','ep-audio.m4s','-c','copy',tmp)
run('-xerror','-i',tmp,'-f','null','-')
frames=imageio_ffmpeg.read_frames(str(tmp))
meta=next(frames)
frames.close()
print(meta)
if meta['size']!=(1920,1080) or not meta['audio_codec'] or abs(meta['duration']-233)>2: raise SystemExit('Verification failed')
tmp.rename(output)
for name in ['ep-video.m4s','ep-audio.m4s']:Path(name).unlink()
print('Verified',output)
