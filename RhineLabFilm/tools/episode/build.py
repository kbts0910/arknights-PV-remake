"""Build the local captioned video essay, chapter index and narration from one cue sheet."""
from pathlib import Path
import csv,math,subprocess,sys
import numpy as np,cv2 as cv,imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'release/episode'
OUT.mkdir(parents=True,exist_ok=True)
R=ROOT/'review/full/post'
if not R.is_dir():R=ROOT/'study/post'
rows=list(csv.reader(Path(__file__).with_name('cues.tsv').read_text('utf-8-sig').splitlines(),delimiter='\t'))[1:]
FPS=25
N=200
W,H=1920,1080
cv.setNumThreads(2)
def stamp(n,sub=False):
    s=n//FPS
    return f'{s//3600:02}:{s//60%60:02}:{s%60:02},{n%25*40:03}' if sub else f'{s//60:02}:{s%60:02}'
def outline():
    voice=['# 访问 · 把镜头拆开看','本地剪辑稿，适合录制旁白。每段 8 秒，竖线两边的旁白各约 4 秒。画面帧号从 0 起算。']
    srt=[];chap=[];last=None
    for i,(ch,title,kind,start,path,v,n,a,b) in enumerate(rows):
        if last!=ch:
            chap.append(stamp(i*N)+' '+ch+' · '+title)
            voice.append('## '+chap[-1])
            last=ch
        voice.extend([f'### {stamp(i*N)}　{title}',f'画面　{labels[kind]}　F{int(start):04}　{path}',a+'　|　'+b])
        for j,line in enumerate([a,b]):
            f=i*N+j*N//2
            srt.append(f'{2*i+j+1}\n{stamp(f,True)} --> {stamp(f+N//2,True)}\n{line}')
    for name,parts,sep in [('Narration.md',voice,'\n\n'),('Chapters.txt',chap,'\n'),('Narration.srt',srt,'\n\n')]:
        (OUT/name).write_text(sep.join(parts)+'\n','utf8')
labels=dict(film='复刻成片',cam='观察相机',model='白模与图层',quad='四窗对照',post='渲染层  /  合成后',proof='三版对照')
fonts=ROOT/'assets/private'
carbon='#171614';amber='#b64810';muted='#635e56';paper='#f2efe9'
def card(i,row):
    ch,title,kind,start,path,value,note,a,b=row
    im=Image.new('RGB',(W,H),paper);d=ImageDraw.Draw(im)
    def text(x,y,s,size,fill=carbon,weight=0,limit=1800,anchor='lm'):
        file=fonts/['NotoSansSC-Medium.ttf','NotoSansSC-Bold.ttf','arialbd.ttf','Novecentosanswide-DemiBold.otf'][weight]
        while True:
            font=ImageFont.truetype(str(file),size)
            if d.textlength(s,font=font)<=limit:break
            size-=1
        d.text((x,y),s,font=font,fill=fill,anchor=anchor)
    d.rectangle((0,0,1920,98),fill='#e6e1d9')
    d.rectangle((64,29,344,76),fill=carbon)
    text(204,51,'RHINE LAB',27,paper,3,240,'mm')
    text(366,50,'访问    /    制作档案',28,carbon,1)
    text(1430,51,'BLENDER    +    PYTHON',21,muted,3,290)
    text(1856,51,f'{i+1:02}   /   {len(rows):02}',25,carbon,3,anchor='rm')
    # Registration marks and an offset shadow on the light table.
    d.rectangle((74,137,1354,856),fill='#d4cfc7')
    for x in [53,1355]:
        for y in [115,857]:
            d.line((x-7,y,x+7,y),fill=muted,width=2)
            d.line((x,y-7,x,y+7),fill=muted,width=2)
    d.rectangle((63,125,1344,846),outline='#aca59c',width=1)
    d.rectangle((1394,126,1856,187),fill=carbon)
    d.rectangle((1394,126,1405,187),fill='#ef762e')
    text(1426,154,f'{ch}    /    {labels[kind]}',27,paper,limit=412)
    cut=(len(title)+1)//2 if len(title)>9 else len(title)
    if cut<len(title) and title[cut] in '，的？':cut+=1
    for j,part in enumerate([title[:cut],title[cut:]]):
        if part:text(1392,263+j*67,part,52,carbon,1,466)
    d.line((1394,391,1856,391),fill='#bcb6ad',width=2)
    for n in range(47):
        x=1394+10*n
        d.line((x,391,x,391+(13 if n%5==0 else 6)),fill='#8b8176',width=1)
    text(1394,493,value,69,amber,2,452)
    text(1394,570,note,30,carbon,0,457)
    d.line((1394,689,1856,689),fill='#aba397',width=2)
    d.rectangle((1394,720,1405,738),fill=carbon)
    text(1418,728,'工程索引     /     FILE',22,muted)
    text(1394,791,path,30,carbon,2,458)
    text(65,888,'F '+str(start).zfill(4),23,carbon,2)
    text(198,887,'静帧前后对照' if kind in ('post','proof') else '片段起帧     /     25 fps',21,muted)
    text(1855,888,stamp(i*N)+'   /   '+stamp(N*len(rows)),23,muted,2,anchor='rm')
    subs=[]
    for line in (a,b):
        d.rectangle((0,910,W,1040),fill=paper)
        d.line((64,921,1856,921),fill='#cbc5bc',width=1)
        text(960,974,line,44,carbon,0,1740,'mm')
        subs.append(np.array(im)[910:1040,:,::-1].copy())
    return cv.cvtColor(np.array(im),cv.COLOR_RGB2BGR),subs
def proofs(f):
    # Reuse the actual review plates, including the superseded version.
    name={1000:'Focus',4100:'Dorothy',7631:'Coupling'}[f]
    source=ROOT/('review' if f==1000 else 'review/full')/(name+'.png')
    if not source.is_file():source=ROOT/'study'/(name+'.png')
    src=Image.open(source).convert('RGB')
    im=Image.new('RGB',(1280,720),'#e7e3dc')
    d=ImageDraw.Draw(im)
    font=ImageFont.truetype(str(fonts/'NotoSansSC-Medium.ttf'),28)
    for j,t in enumerate(('原片','调整前','调整后')):
        x=14+j*420
        d.rectangle((x,41,x+411,101),fill='#171614')
        d.text((x+18,70),t,anchor='lm',font=font,fill='#f4f2ec')
        if f==1000:
            for row,y in enumerate((350,588)):
                pic=src.crop((16+512*j,y,512+512*j,y+160))
                im.paste(pic.resize((412,133)),(x,196+row*242))
        else:
            w=src.width//3
            h=710 if f==4100 else 716
            pic=src.crop((j*w,54,(j+1)*w,54+h))
            im.paste(pic.resize((412,round(412*h/w)),Image.Resampling.LANCZOS),(x,380-round(206*h/w)))
    if f==1000:
        for j,t in enumerate(['F 1000    /    载入成功','F 0900    /    一般商业用途']):
            d.text((16,152+j*242),t,anchor='lm',font=font,fill=carbon)
    d.text((14,663),{1000:'核对笔画的连接处',4100:'固定外框，比较脸部与肩线的宽度',7631:'观察两只卷盘之间的透明带'}[f],anchor='lm',font=font,fill=muted)
    return cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)
def frames(i):
    row=rows[i];kind=row[2];start=int(row[3]);im,subs=card(i,row)
    if kind=='proof':
        proof=proofs(start)
    elif kind=='post':
        before,after=[cv.resize(cv.imread(str(p/f'{start:04d}.png')),(1280,720),interpolation=cv.INTER_AREA) for p in (R/'before',R)]
    else:
        src=ROOT/'renders'/('Visit-Full.mp4' if kind=='film' else 'Visit-Bilibili.mp4')
        video=cv.VideoCapture(str(src))
        video.set(cv.CAP_PROP_POS_FRAMES,start)
    for j in range(N):
        v=im[126:846,64:1344]
        if kind=='proof':
            v[:]=proof
            x=434 if j<100 else 854
            cv.rectangle(v,(x,101),(x+411,107),(32,99,209),-1)
            if start==1000:
                for offset,y in [(126,196),(166,438)]:
                    cv.rectangle(v,(x+offset,y+19),(x+offset+78,y+113),(26,87,211),2)
        elif kind=='post':
            k=int(640+630*math.cos(2*math.pi*j/N))
            v[:,:k]=before[:,:k];v[:,k:]=after[:,k:]
            v[:,k-3:k+3]=(30,102,227)
            for txt,x in [('BLENDER',18),('COMPOSITE',1076)]:
                if (x==18 and k<215) or (x!=18 and k>1060):continue
                cv.rectangle(v,(x,18),(x+184,62),(20,22,23),-1)
                cv.putText(v,txt,(x+12,49),cv.FONT_HERSHEY_SIMPLEX,.82,(235,239,242),2,cv.LINE_AA)
        else:
            ok,p=video.read()
            assert ok,(i,j)
            if kind=='model':p=p[1152:,116:1908]
            if kind=='cam':p=p[1152:,1932:3724]
            if kind=='quad':
                v[:]=(212,219,225)
                for ix,x in enumerate([116,1932]):
                    for iy,y in enumerate([72,1152]):
                        dst=v[2+360*iy:357+360*iy,4+640*ix:635+640*ix]
                        cv.resize(p[y:y+1008,x:x+1792],(631,355),dst=dst)
            else:cv.resize(p,(1280,720),dst=v,interpolation=cv.INTER_LINEAR)
            if kind in ('cam','quad','model'):
                # Recolour the old monitor's guide lines only, leave both footage windows untouched.
                pane=v[360:] if kind=='quad' else v
                mask=cv.inRange(cv.cvtColor(pane,cv.COLOR_BGR2HSV),(30,48,110),(93,255,255))
                pane[mask>0]=(43,131,234)
            if kind=='quad':
                for z,label in enumerate(('01  SOURCE','02  BLENDER','03  MODEL','04  CAMERA')):
                    x,y=12+640*(z%2),10+360*(z//2)
                    cv.rectangle(v,(x,y),(x+152,y+34),(19,21,23),-1)
                    cv.putText(v,label,(x+9,y+24),cv.FONT_HERSHEY_SIMPLEX,.60,(236,240,244),1,cv.LINE_AA)
        im[910:1040]=subs[int(j>=N//2)]
        im[1056:1061,64:1856]=(199,206,212)
        im[1056:1061,64:64+round(1792*(i*N+j+1)/(len(rows)*N))]=(32,99,209)
        yield im
    if kind not in ('post','proof'):video.release()
if __name__=='__main__':
    outline()
    if '--text' in sys.argv:sys.exit(0)
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','25','-i','-','-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','10','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(OUT/'Visit-Making.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i,row in enumerate(rows):
            print(i,row[1],flush=True)
            for im in frames(i):enc.stdin.write(memoryview(im))
        enc.stdin.close()
        if enc.wait():raise RuntimeError('encode failed')
