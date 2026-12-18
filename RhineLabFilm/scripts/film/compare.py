"""Local review media. The original is visible only in comparison materials."""
from pathlib import Path
import os, argparse, json, subprocess
from functools import lru_cache
import numpy as np
import cv2 as cv
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from timeline import ROOT, DURATION, FPS
from verify import PATH, MOV, SRC, digest
os.chdir(ROOT)
PAIR=PATH/'pairs'
PAIR.mkdir(parents=True,exist_ok=True)
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
CUTS=[
 (0,'片头',[46,110]),
 (169,'访问许可',[181,251,335,383]),
 (422,'权限核验',[455,507,552,611]),
 (673,'档案阵列',[682,699,755,814]),
 (855,'解密',[870,909,958,1000]),
 (1025,'读盘',[1045,1122,1166,1284]),
 (1310,'特里蒙',[1315,1386,1470]),
 (1489,'科室检索',[1498,1612,1710,1806]),
 (1818,'总辖构件科',[1859,1980,2100,2318]),
 (2360,'结构科',[2422,2550,2676,2820,2962]),
 (3026,'能量科',[3084,3201,3330,3464,3590]),
 (3636,'源石技艺应用科',[3688,3753,3897,4102]),
 (4187,'生态科',[4246,4311,4536,4666]),
 (4700,'科学考察科',[4776,4853,4996,5141]),
 (5176,'抽离',[5196,5214,5230,5266,5294,5315,5331,5364]),
 (5397,'事务科',[5414,5464,5581,5776,5902]),
 (5922,'标志',[5943,5988,6077,6117]),
 (6140,'机密档案',[6162,6200,6267,6354,6473,6550,6607]),
 (6636,'海顿制药',[6654,6707,6757,6804,6849,6882]),
 (6886,'嵌合实验',[6901,6966,7008]),
 (7017,'炎魔实验',[7028,7099,7118,7144,7184,7200,7254,7292,7336,7407]),
 (7439,'转移',[7442,7448,7500,7517,7584,7637,7658]),
 (7663,'警告',[7668,7720,7763,7800]),
 (7834,'片尾',[7866,7900])]
STILLS={n:label for _,label,ids in CUTS for n in ids}
def code(f):
    return f'{f//1500:02d}:{f//25%60:02d}:{f%25:02d}'
def chapter(f):
    return next(label for a,label,_ in reversed(CUTS) if f>=a)

@lru_cache(maxsize=6)
def font(size):
    candidates=[Path('assets/private/msyh.ttc'),Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/msyh.ttc',
                Path('assets/private/NotoSansSC-Medium.ttf')]
    return ImageFont.truetype(str(next(q for q in candidates if q.is_file())),size)
@lru_cache(maxsize=6)
def base(label,scale):
    k=scale
    im=Image.new('RGB',(1920*k,60*k),'#171d1e')
    d=ImageDraw.Draw(im)
    for x,t,c in [(25,'原片','#dedbd0'),(984,'Blender 重建','#c5ed70')]:
        d.rectangle(((x-4)*k,18*k,(x-1)*k,41*k),fill=c)
        d.text(((x+13)*k,28*k),t,font=font(22*k),fill=c,anchor='lm')
    d.text((940*k,28*k),label,font=font(20*k),fill='#a7b3b6',anchor='rm')
    d.line((960*k,8*k,960*k,52*k),fill='#485353',width=k)
    return np.asarray(im)[:,:,::-1].copy()
def header(f,k):
    top=base(chapter(f),k).copy()
    for x,t in [(1610,'F %04d'%f),(1751,code(f))]:
        cv.putText(top,t,(x*k,38*k),cv.FONT_HERSHEY_DUPLEX,.68*k,(214,227,229),k,cv.LINE_AA)
    return top
def save(f,frames):
    sheet=np.vstack((header(f,2),np.hstack(frames)))
    assert cv.imwrite(str(PAIR/f'{f:04d}.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,97,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    small=cv.resize(sheet,(1280,400),interpolation=cv.INTER_AREA)
    return small

STUDIES=[2586,3225,3767,4301,4960]
PORTRAITS=[3000,3600,4100,4650]
def closeup(frames,name,left=870,y=157,height=744,proof=None):
    # A 1:1 detail from each 1080p original. No scaling of the artwork.
    source=cv.VideoCapture(str(SRC))
    film=None if proof else cv.VideoCapture(str(MOV))
    rows=[]
    for f in frames:
        stack=[]
        for video in [source,film]:
            if video is None:
                img=cv.imread(str(ROOT/'cache'/proof[f]/f'{f:04d}.png'))
            else:
                video.set(1,f)
                ok,img=video.read()
                assert ok and abs(video.get(0)-f*1000/FPS)<.1
            assert img is not None and img.shape==(1080,1920,3),f
            stack.append(img[y:y+height,left:left+960].copy())
        title=header(f,1)
        if proof:
            im=Image.fromarray(title[:,:,::-1])
            ImageDraw.Draw(im).text((1200,29),'样帧',font=font(20),anchor='lm',fill='#a1aeb0')
            title=np.asarray(im)[:,:,::-1]
        rows.extend([title,np.hstack(stack)])
    source.release()
    if film is not None:film.release()
    assert cv.imwrite(str(PATH/(name+'.jpg')),np.vstack(rows),[cv.IMWRITE_JPEG_QUALITY,97,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])

def contact():
    # Six consecutive landmarks on each sheet, and one compact overview.
    samples=[251,814,1166,1386,1710,2100,2962,3590,4102,4536,4996,5315,
             5581,6077,6550,6707,6849,6966,7099,7144,7500,7763,7900]
    tiles=[]
    for f in samples:
        row=cv.imread(str(PAIR/f'{f:04d}.jpg'))
        tiles.append(cv.resize(row,(960,300),interpolation=cv.INTER_AREA))
    tiles.append(np.full_like(tiles[0],(30,29,23)))
    result=np.vstack([np.hstack(tiles[i:i+2]) for i in range(0,len(tiles),2)])
    assert cv.imwrite(str(PATH/'Overview.jpg'),result,[cv.IMWRITE_JPEG_QUALITY,93])

def index(video):
    data=dict(groups=CUTS,video=video,frames=DURATION,fps=FPS,
              study=(ROOT/'renders/Visit-Bilibili.mp4').is_file())
    template=Path(__file__).with_name('viewer.html').read_text('utf8')
    (PATH/'index.html').write_text(template.replace('/*__VISIT__*/',json.dumps(data,ensure_ascii=False)),'utf8')

def compare(stills_only=False):
    src,movie=[cv.VideoCapture(str(n)) for n in (SRC,MOV)]
    output=PATH/'Compare.mp4'
    partial=PATH/'Compare.partial.mp4'
    cache=PATH/'Review.json'
    checksum=dict(source=digest(SRC),film=digest(MOV))
    video=False
    if stills_only and output.is_file() and cache.is_file():
        record=json.loads(cache.read_text('utf8'))
        video=record.get('media')==checksum and record.get('comparison')==digest(output)
    if not stills_only:
        cmd=[FFMPEG,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24',
             '-video_size','1920x600','-framerate',str(FPS),'-i','pipe:0','-i',str(MOV),
             '-map','0:v:0','-map','1:a:0','-t',f'{DURATION/FPS:.2f}','-c:a','copy',
             '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
             '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-c:v','libx264','-preset','fast','-crf','15','-threads','10','-g','25',
             '-video_track_timescale','25000','-movflags','+faststart','-metadata',
             'title=莱茵生命：访问  •  原片与 Blender 重建对照',str(partial)]
        enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        frame=np.empty((600,1920,3),np.uint8)
    page=[]
    pages=0
    try:
        for f in (sorted(STILLS) if stills_only else range(DURATION)):
            frames=[]
            for v in (src,movie):
                if stills_only:v.set(1,f)
                ok,img=v.read()
                assert ok and img.shape==(1080,1920,3) and abs(v.get(0)-f*1000/FPS)<.1,f
                frames.append(img)
            if f in STILLS:
                page.append(save(f,frames))
                if len(page)==6 or f==max(STILLS):
                    pages+=1
                    assert cv.imwrite(str(PATH/f'Sheet-{pages:02d}.jpg'),np.vstack(page),[cv.IMWRITE_JPEG_QUALITY,95])
                    page=[]
            if not stills_only:
                frame[:60]=header(f,1)
                for n,img in enumerate(frames):
                    dst=frame[60:,n*960:(n+1)*960]
                    cv.resize(img,(960,540),dst,interpolation=cv.INTER_AREA)
                enc.stdin.write(frame.data)
                if f%500==0:print('Side-by-side',f,flush=True)
    finally:
        src.release()
        movie.release()
        if not stills_only:
            enc.stdin.close()
            if enc.wait():raise RuntimeError('Comparison encoder failed')
    if not stills_only:
        stream=cv.VideoCapture(str(partial))
        assert [stream.get(i) for i in (3,4,5,7)]==[1920,600,FPS,DURATION]
        stream.release()
        partial.replace(output)
        video=True
    contact()
    closeup(STUDIES,'Studies')
    closeup(PORTRAITS,'Personnel',883,84,848)
    index(video)
    result=dict(media=checksum,comparison=digest(output) if video else None,pairs=len(STILLS),sheets=pages)
    cache.write_text(json.dumps(result,indent=2),'utf8')
    print('Review',result,flush=True)
if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('--stills-only',action='store_true')
    compare(opt.parse_args().stills_only)
