"""Two complete 1080p frames, with the labels in separate 72px bands."""
from pathlib import Path
import imageio_ffmpeg as ff,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',29)
num=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
for i,title in enumerate(['原片    /    ORIGINAL','复刻    /    REMAKE   07']):
 im=Image.new('RGB',(1920,72),(22,25,28))
 d=ImageDraw.Draw(im)
 d.rectangle((42,21,47,50),fill=('#97acb9' if i==0 else '#bd6266'))
 d.text((71,34),title,font=font,anchor='lm',fill='#f2f4f5')
 d.text((1875,34),'A Necessary Message      /      00:00 – 00:20      ·      25 FPS',font=num,anchor='rm',fill='#bfc6cc')
 im.save(D/'review'/f'band{i}.png')
def run(args):
 sp.run([ff.get_ffmpeg_exe(),'-hide_banner','-v','error','-nostdin','-y',*args],cwd=D,check=True)
run(['-t','20','-i','../A Necessary Message.mp4','-i','Snowfield_01.mp4','-i','review/band0.png','-i','review/band1.png','-filter_complex','[0:v]trim=end_frame=500,settb=1/25,setpts=N[ref];[1:v]trim=end_frame=500,settb=1/25,setpts=N[rem];[2:v]format=yuv420p,setsar=1,settb=1/25,setpts=N[a];[3:v]format=yuv420p,setsar=1,settb=1/25,setpts=N[b];[a][ref][b][rem]vstack=inputs=4,settb=1/25,setpts=N[v]','-map','[v]','-map','1:a:0','-c:a','copy','-r','25','-frames:v','500','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','-colorspace','bt709','-pix_fmt','yuv420p','-t','20','-movflags','+faststart','Full_Comparison.mp4'])
run(['-xerror','-i','Full_Comparison.mp4','-progress','pipe:1','-stats_period','100','-f','null','-'])
print(next(ff.read_frames(str(D/'Full_Comparison.mp4'))))
