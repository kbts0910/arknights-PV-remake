"""Decode the exported file against the supplied master. No output feeds the render."""
import numpy as np,cv2,subprocess,os,json,csv,imageio_ffmpeg
from pathlib import Path
from scipy.signal import correlate,correlation_lags
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parents[1])
ff=imageio_ffmpeg.get_ffmpeg_exe()
out=Path('review');out.mkdir(exist_ok=True);(out/'pairs').mkdir(exist_ok=True)
src='reference/source.mp4';preview='renders/Visit.mp4'
a=cv2.VideoCapture(src);b=cv2.VideoCapture(preview)
for v in (a,b):assert (v.get(3),v.get(4),v.get(5))==(1920,1080,25)
assert b.get(7)==856
a.set(1,169)
moments={169:'白场',177:'访问许可',191:'打字完成',237:'标志描边',245:'标志成形',258:'符号旋转',285:'身份验证',355:'身份确认',400:'读取请求',462:'处理中',493:'权限展开',512:'圆环扫描',525:'闪断',550:'核心脉冲',560:'卫星轨道',569:'欢迎闪屏',593:'公司名称',650:'内部数据库',670:'退场',680:'阵列入场',696:'第一轮波浪',710:'俯视阵列',739:'反向回传',758:'定位',770:'选档',789:'第一次抽取',820:'第二次抽取',827:'抬升',841:'离开阵列',860:'双向解密',900:'接合',930:'保密等级',955:'扫描线回收',968:'转向',976:'解密开始',980:'过渡',985:'双环',1000:'载入成功',1024:'正面推进'}
groups=[[177,245,355,512,560,650],[680,696,739,758,789,827],[860,900,955,980,1000,1024]]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
def banner(f,width=1920,height=62,detail=False):
 im=Image.new('RGB',(width,height),(27,30,31));d=ImageDraw.Draw(im)
 d.text((23,12),'原片',font=font,fill='#f3eee9')
 d.text((width//2+23,12),'Blender 重建',font=font,fill='#ffb364')
 if detail:d.text((128,12),moments[f],font=font,fill='#adafad')
 d.text((width-280,18),f'F {f:04d}     /     {f/25:05.2f} s',font=small,fill='#dfdfdc')
 return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x602','-r','25','-i','pipe:0','-i',preview,'-map','0:v:0','-map','1:a:0','-c:a','copy','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'Compare.mp4')]
cmp=subprocess.Popen(cmd,stdin=subprocess.PIPE)
rows=[];sheet={};prev=None
# Original-size crops from the decoded MP4. Keep reference pixels confined to review/.
type_regions={
 191:[(725,498,470,79)],330:[(742,998,452,79)],355:[(15,86,360,154),(435,397,450,270),(907,498,421,80),(1503,918,407,83)],
 462:[(907,498,421,80)],512:[(680,497,560,85)],650:[(688,379,544,317),(738,998,452,79)],
 710:[(922,461,445,157)],789:[(922,461,445,157)],930:[(1150,457,480,115)],1000:[(513,276,354,570),(756,998,408,79)]}
for start,end,_ in json.loads(Path('assets/captions.json').read_text('utf8')):
 if start not in (278,570,990):
  type_regions.setdefault((start+end)//2,[]).append((742,998,452,79))
type_regions.update({400:[(907,498,421,80)],545:[(680,497,560,85)],593:[(720,464,480,70)]})
type_rows=[]
def type_crops(f,left,right):
 for x,y,w,h in type_regions.get(f,[]):
  row=np.full((h+2,1280,3),(27,30,31),np.uint8)
  for i,im in enumerate((left,right)):
   start=i*640+(640-w)//2
   row[:h,start:start+w]=im[y:y+h,x:x+w]
   cv2.putText(row,f'{f:04d}',(640*i+4,h//2+5),cv2.FONT_HERSHEY_SIMPLEX,.4,(180,180,180),1,cv2.LINE_AA)
  type_rows.append(row)
for f in range(169,1025):
 ok,x=a.read();good,y=b.read()
 assert ok and good,f
 # Every frame, including the deliberate flashes, is retained in the statistics.
 diff=cv2.absdiff(x,y);err=float(np.mean(cv2.cvtColor(diff,6)))
 change=0. if prev is None else float(cv2.mean(cv2.absdiff(prev,y))[0]);prev=y
 rows.append([f,f-169,round(f/25,2),round(err,3),round(change,3)])
 pair=np.hstack((x,y))
 type_crops(f,x,y)
 cmp.stdin.write(banner(f).data);cmp.stdin.write(cv2.resize(pair,(1920,540),interpolation=3).data)
 if f in moments:
  full=np.vstack((banner(f,3840,62,True),pair))
  cv2.imwrite(str(out/f'pairs/{f:04d}.jpg'),full,[1,97])
  if any(f in g for g in groups):
   sheet[f]=np.vstack((banner(f,1536,54,True),cv2.resize(pair,(1536,432),interpolation=3)))
 if f%100==0:print(f,flush=True)
cmp.stdin.close();assert cmp.wait()==0
assert not b.read()[0];a.release();b.release()
heading=Image.new('RGB',(1280,60),(27,30,31))
pen=ImageDraw.Draw(heading)
pen.text((32,12),'原片',font=font,fill='#f3eee9')
pen.text((672,12),'Blender 重建',font=font,fill='#ffb364')
cv2.imwrite(str(out/'Type.png'),np.vstack([np.asarray(heading)[:,:,::-1],*type_rows]))
for i,g in enumerate(groups):
 cv2.imwrite(str(out/f'{i+1:02d}.jpg'),np.vstack([sheet[f] for f in g]),[1,96])
with open(out/'frames.csv','w',newline='') as csvfile:
 w=csv.writer(csvfile);w.writerow(['source','preview','seconds_source','mean_absolute_rgb_error_gray_8bit','blue_change_from_previous']);w.writerows(rows)
def audio(file,start):
 cmd=[ff,'-v','error','-i',file,'-vn','-ss',str(start),'-t','34.24','-ac','1','-ar','24000','-f','f32le','pipe:1']
 return np.frombuffer(subprocess.check_output(cmd),np.float32)
l=audio(src,6.76);r=audio(preview,0)
assert min(len(l),len(r))>=821750,(len(l),len(r))
c=correlate(r,l,method='fft')
lag=correlation_lags(len(r),len(l))[np.argmax(c)]
stats={'frame_count':len(rows),'duration':len(rows)/25,'width':1920,'height':1080,'fps':25,'audio_offset_samples_at_24khz':int(lag),'normalized_audio_correlation':round(float(np.max(c)/np.linalg.norm(l)/np.linalg.norm(r)),6),'comparison_frames':len(moments)}
for start,end in [(169,672),(673,770),(771,852),(853,970),(971,1024)]:
 stats[f'{start}-{end}']=round(float(np.mean([row[3] for row in rows if start<=row[0]<=end])),3)
print(stats)
(out/'metrics.json').write_text(json.dumps(stats,indent=2))
assert abs(lag)<48 and stats['normalized_audio_correlation']>.97
