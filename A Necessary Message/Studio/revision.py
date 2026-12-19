"""Rebuild selected shots and keep the previous deliveries and cut library intact.
Revision 13 renders only the red silk shots listed in EDITS. The title shot
revised in 12 is read from revision12, the shots revised in 10 from revision10,
every other shot from the cut library.
Bake once with python -m S02.verse.knots, relax and dye, python -m
S02.verse.ember.trace measure and python -m Studio.silklight verse,
then run python -m Studio.revision render, join, compare and full.
"""
from .master import CUTSHEET
from .encode import CACHE, ROOT, WATCH, SOURCE, addaudio, cut, image, part, verify, c, sys
from .encode import runner, options, working, compare as stack

WORK=CACHE/'revision13'
WORK.mkdir(exist_ok=True)
EDITS=(746,845,1097)
# First match wins.
EARLIER=((CACHE/'revision12',(605,746)),
         (CACHE/'revision10',(0,605,746,845,2316,2416,2683)))
TIMES=[0]+CUTSHEET
OUT=WATCH/'Remake_13.mp4'
BEFORE=WATCH/'Remake_12.mp4'
REVIEW=WATCH/'Changes_13.mp4'
FULL=WATCH/'Full_Comparison_13.mp4'

def frame(n):
 if n>=500:return image(n)
 sys.path.insert(0,str(ROOT/'S01'))
 try:
  from composite import roll
 finally:
  sys.path.pop(0)
 return c.copyMakeBorder(roll(n),256,264,0,0,c.BORDER_CONSTANT)

def reel(a,b):
 if a in EDITS:return WORK/part(a,b).name
 for folder,shots in EARLIER:
  if a in shots:return folder/part(a,b).name
 return part(a,b)

def join():
 addaudio([(reel(a,b),a,b) for a,b in zip(TIMES,TIMES[1:])],OUT)
 verify(OUT,TIMES[-1],deep=True)

def compare():
 from PIL import Image,ImageDraw,ImageFont
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',28)
 small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
 shots=[(806,856,600,170,640,'33 秒红带明暗与雪粒'),
        (858,908,560,568,380,'35 秒下方缎带的形状'),
        (1000,1075,880,150,720,'红绸的光线与颜色')]
 paths=[]
 for a,b,x,y,size,title in shots:
  band=Image.new('RGB',(1920,168),(23,26,30))
  d=ImageDraw.Draw(band)
  for j,label in enumerate(['原片','修订 12','修订 13']):
   left=j*640
   d.rectangle((left+25,23,left+30,55),fill=['#b2c7d8','#bebdc3','#e89776'][j])
   d.text((left+50,38),label,font=font,anchor='lm')
   d.text((left+24,119),title,font=small,anchor='lm',fill='#efece7')
   d.text((left+610,119),f'{a//25} - {b//25} s',font=small,anchor='rm',fill='#b2c7d8')
  header=WORK/f'band_{a}.png'
  band.save(header)
  inputs=[]
  graph=[]
  for j,src in enumerate((SOURCE,BEFORE,OUT)):
   inputs+=['-ss',a/25,'-t',(b-a)/25,'-threads',3,'-i',src]
   graph+=[f'[{j}:v]settb=1/25,setpts=N,split=2[full{j}][roi{j}]',
           f'[full{j}]crop=1920:816:0:132,scale=640:272:flags=lanczos,setsar=1[f{j}]',
           f'[roi{j}]crop={size}:{size}:{x}:{y},scale=640:640:flags=lanczos,setsar=1[d{j}]']
  graph+=['[3:v]format=yuv420p,setsar=1,settb=1/25,setpts=N,split=2[one][two]',
          '[one]crop=1920:80:0:0[h1]','[two]crop=1920:88:0:80[h2]',
          '[f0][f1][f2]hstack=inputs=3[f]','[d0][d1][d2]hstack=inputs=3[d]',
          '[h1][f][h2][d]vstack=inputs=4,settb=1/25,setpts=N[v]']
  path=WORK/f'proof_{a}.mp4'
  runner('-filter_complex_threads',4,*inputs,'-i',header,'-filter_complex',';'.join(graph),
         '-map','[v]','-frames:v',b-a,'-an','-r',25,*options('15','veryfast'),path)
  verify(path,b-a)
  paths.append(path)
 listing=WORK/'changes.ffconcat'
 listing.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\n" for p in paths))
 audio=[f'[1:a]atrim=start={a/25}:end={b/25},asetpts=PTS-STARTPTS[a{j}]'
        for j,(a,b,*_) in enumerate(shots)]
 audio.append(''.join(f'[a{j}]' for j in range(len(shots)))+f'concat=n={len(shots)}:v=0:a=1[m]')
 tmp=working(REVIEW)
 runner('-f','concat','-safe',0,'-i',listing,'-i',OUT,'-filter_complex',';'.join(audio),
        '-map','0:v','-map','[m]','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',tmp)
 meta=verify(tmp,sum(b-a for a,b,*_ in shots),deep=True)
 assert meta['audio_codec']=='aac'
 tmp.replace(REVIEW)

def full():
 # The whole film as in Full_Comparison.mp4: source above, revision 13 below,
 # both 1920 x 1080 frames intact with the labels outside them.
 stack(OUT,FULL,0,TIMES[-1],'13',WORK)
 meta=verify(FULL,TIMES[-1],(1920,2304),deep=True)
 assert meta['audio_codec']=='aac'

if __name__=='__main__':
 if sys.argv[1]=='render':
  for a in list(map(int,sys.argv[2:])) or EDITS:
   if a not in EDITS:raise ValueError(a)
   b=TIMES[TIMES.index(a)+1]
   cut(a,b,reel(a,b),frame)
 elif sys.argv[1]=='join':join()
 elif sys.argv[1]=='compare':compare()
 elif sys.argv[1]=='full':full()
 else:raise ValueError(sys.argv[1])
