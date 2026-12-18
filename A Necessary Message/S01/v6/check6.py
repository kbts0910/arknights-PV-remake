"""Final checks made from the encoded footage. Run from S01."""
import cv2 as c, numpy as np, json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from coat import shot
from coat.separate import pathmap
c.setNumThreads(2)
layers=json.loads(Path('full.json').read_text(encoding='utf8'))['layers']
for ob in layers:assert Path(ob['file']).exists(),ob['file']
for n in range(450,500):
 t=max(k for k in shot.TIMES if k<=n)
 active=[o for o in layers if o['keys'][0][0]<=n<=o['keys'][-1][0]]
 for kind,qty in [('D01_Snow_clean',1),('D03_Cape',1),('D05_Locks',1),('D06_Brush',int(t in shot.gusts))]:
  v=[o for o in active if o['name'].startswith(kind)]
  assert len(v)==qty,(n,kind)
  for o in v:
   if kind=='D03_Cape':assert o['wind'][5]==0 and o['wind'][7]==0
   else:assert 'wind' not in o
   if kind in ('D05_Locks','D06_Brush'):assert o['name'].endswith('_'+str(t))
for t in shot.locks:
 lock=shot.get('separate/lock_'+str(t))
 gate=c.dilate(pathmap(t),np.ones((7,7),np.uint8))
 assert not np.any(lock[:,:,3][gate==0])
print('Layer separation verified on all 50 frames. No ink outside 17 lock mattes.')
paths=['../A Necessary Message.mp4','v5/Snowfield_01.mp4','Snowfield_01.mp4']
pics={}
times=[452,462,468,471,474,477,484,487,490,493,496,499]
for path in paths:
 v=c.VideoCapture(path)
 v.set(1,449)
 for n in range(449,500):
  ret,fr=v.read()
  assert ret,(path,n)
  pics.setdefault(n,[]).append(fr[256:816,900:1420].copy())
 v.release()
table=[]
for n in range(450,500):
 imgs=np.stack(pics[n])[:,:,:,1].astype(np.float32)
 # Area of the outer fan, safely beyond the intact tip in F487 and F493.
 outer=imgs[:,397:531,381:444]
 black=(outer<160).mean(axis=(1,2))
 err=abs(imgs[1:,10:550,120:503]-imgs[:1,10:550,120:503]).mean(axis=(1,2))
 table.append([n,*black,*err])
 if n in (487,490,493):print(n,'dark pixels [%] ref V5 V6',(black*100).round(3))
a=np.array(table)
print('MAE x1020:1403 y266:806 mean V5 V6',a[:,-2:].mean(0).round(3))
np.savetxt('review/fringe6.csv',a,header='frame,ref_dark,old_dark,new_dark,old_mae,new_mae',fmt='%.6f',delimiter=',')
def sheet(frames,file):
 im=Image.new('RGB',(1590,120+566*len(frames)),'#171b21')
 d=ImageDraw.Draw(im)
 def label(x,y,txt,size=24,col='#f5f7fa'):
  d.text((x,y),txt,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),fill=col,anchor='lm')
 label(26,37,'A Necessary Message     /     发梢与风痕     18–20 秒',30)
 label(26,88,'25 FPS',19,'#9eb5c1')
 for i,t in enumerate(['原片','第五版','第六版']):
  label(153+i*478,88,t,25,'#d6aa91' if i==2 else '#c6dbe6')
 for i,n in enumerate(frames):
  top=118+i*566
  label(19,top+245,'%.2f s'%(n/25))
  label(19,top+282,'F%03d'%n,21,'#b6cad1')
  for j,k in enumerate(pics[n]):
   im.paste(Image.fromarray(k[:,15:487,::-1]),(145+j*478,top))
 im.save('review/'+file+'.jpg',quality=96,subsampling=0)
sheet([487,490,493,496,499],'Fringe_06')
sheet(times[:7],'Fringe_early_06')
