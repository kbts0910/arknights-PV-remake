from pathlib import Path
import imageio_ffmpeg as ff,subprocess as sp
import re
D=Path(__file__).resolve().parent
src=D.parent/'A Necessary Message.mp4'
out=D/'Snowfield_01.mp4'
meta=next(ff.read_frames(str(out)))
assert meta['size']==(1920,1080) and meta['fps']==25 and meta['audio_codec']
print(meta)
cmd=[ff.get_ffmpeg_exe(),'-nostdin','-y','-v','error','-xerror','-i',str(out),'-t','20','-i',str(src),'-filter_complex',
 '[0:v]crop=1920:560:0:256,setpts=PTS-STARTPTS[a];[1:v]crop=1920:560:0:256,setpts=PTS-STARTPTS[b];[a][b]ssim=stats_file=match.log:shortest=1[c]',
 '-map','[c]','-map','0:a','-f','null','-']
sp.run(cmd,cwd=D,check=True)
vals=[float(q) for q in re.findall(r'All:([0-9.]+)',(D/'match.log').read_text())]
assert len(vals)==500,len(vals)
for a,b in [(0,500),(58,222),(222,232),(232,352),(352,408),(408,456),(456,500)]:
 x=vals[a:b]
 print(a,b,round(sum(x)/len(x),4),'min',a+x.index(min(x)),min(x))
