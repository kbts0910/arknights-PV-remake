"""S01 08 • verify independent exposures and measure the two encoded previews."""
import json
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from coat import shot
from coat.separate import pathmap

cv.setNumThreads(2)
dest=Path('review')
layers=json.loads(Path('full.json').read_text('utf8'))['layers']
for ob in layers:assert Path(ob['file']).exists(),ob['file']
def exposure(n):
 return max(k for k in shot.TIMES if k<=n)

for n in range(446,500):
 t=exposure(n)
 active=[o for o in layers if o['keys'][0][0]<=n<=o['keys'][-1][0]]
 for kind,qty in [('D01_Snow_clean',1),('D03_Cape',1),('D05_Locks',1),('D06_Brush',int(t in shot.gusts)),('D07_SkyInk',1)]:
  parts=[o for o in active if o['name'].startswith(kind)]
  assert len(parts)==qty,(n,kind)
  for o in parts:
   if kind=='D03_Cape':assert o['wind'][5]==0 and o['wind'][7]==0
   else:assert 'wind' not in o
   if kind in ('D05_Locks','D06_Brush','D07_SkyInk'):assert o['name'].endswith('_'+str(t))
   if kind=='D07_SkyInk':
    assert o['z']==30.5
    assert all(row[1:4]==[1060,256,1] and row[-1]==0 for row in o['keys'])
for t in shot.locks:
 lock=shot.get('separate/lock_'+str(t))
 gate=cv.dilate(pathmap(t),np.ones((7,7),np.uint8))
 assert not np.any(lock[:,:,3][gate==0])
 wash=shot.get('accents/Sky_'+str(t))
 assert wash.shape==(560,860,4)
 assert not np.any(wash[378:,:,3])
 assert np.count_nonzero(wash[:,:,3])
print('Checked',len(layers),'tracks. No ink outside',len(shot.locks),'lock mattes. No lower ink from the sky track.')
print('Identical drawing times for the paper, wind and locks. No inherited transform on the sky.')
paths=['../A Necessary Message.mp4','v7/Snowfield_01.mp4','Snowfield_01.mp4']
pics={}
for path in paths:
 v=cv.VideoCapture(path)
 v.set(1,446)
 for n in range(446,500):
  ret,fr=v.read()
  assert ret,(path,n)
  pics.setdefault(n,[]).append(fr[256:816,950:].copy())
 v.release()

table=[]
prev=None
for n in range(446,500):
 raw=np.stack(pics[n])[:,:,:,1].astype(np.float32)
 # Measure the changing upper-right brush field, separate from the tip.
 sky=raw[:,:260,420:890]
 ink=(sky<205).mean(axis=(1,2))*100.
 err=np.abs(sky[1:]-sky[:1]).mean(axis=(1,2))
 motion=np.abs(sky-prev).mean(axis=(1,2)) if prev is not None else np.zeros(3)
 prev=sky
 # Re-use the lower spot previously checked for transient wind on F490.
 fringe=raw[:,397:531,331:394]
 low=(fringe<160).mean(axis=(1,2))*100.
 early=raw[:,:,80:720]
 transition=np.abs(early[1:]-early[:1]).mean(axis=(1,2))
 table.append([n,*ink,*err,*motion,*low,*transition])
 if n in (446,449,452,456,465,477,487,490,493,499):
  print('F%d'%n,'upper <205 [%]',ink.round(2),'lower <160 [%]',low.round(2))
data=np.array(table)
header='frame,ref_ink_pct,v7_ink_pct,v8_ink_pct,v7_mae,v8_mae,ref_motion,v7_motion,v8_motion,ref_fringe_pct,v7_fringe_pct,v8_fringe_pct,v7_boot_mae,v8_boot_mae'
np.savetxt(dest/'wash8.csv',data,header=header,comments='',fmt='%.6f',delimiter=',')
motion_rows=np.array([n-446 for n in shot.locks if n>456])
hold_rows=np.array([n-446 for n in range(457,500) if n not in shot.locks])
for first in [450,456]:
 part=data[first-446:]
 print('F%d..499 sky MAE V7,V8'%first,part[:,4:6].mean(0).round(3))
 print('F%d..499 sky coverage ref,V7,V8'%first,part[:,1:4].mean(0).round(2))
print('Frame change G MAE, ref,V7,V8 on each new drawing after F456',data[motion_rows,6:9].mean(0).round(3))
print('Frame change G MAE, ref,V7,V8 on held drawings after F456',data[hold_rows,6:9].mean(0).round(3))
print('F446..455 transition G MAE V7,V8',data[:10,-2:].mean(0).round(3))

@lru_cache(None)
def font(px):
 return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',px)
def sheet(frames,file,title,bounds,enhance=False):
 x1,y1,x2,y2=bounds
 w,h=x2-x1,y2-y1
 rows=len(frames)
 im=Image.new('RGB',(156+(w+7)*3,130+(h+7)*rows),'#161b21')
 d=ImageDraw.Draw(im)
 def label(x,y,txt,size=24,col='#f5f7fa',anchor='lm'):
  d.text((x,y),txt,font=font(size),fill=col,anchor=anchor)
 label(26,39,'A Necessary Message     /     '+title,30)
 label(im.width-25,40,'三列同倍率增强对比度' if enhance else '原始亮度   ·   同帧局部',21,'#adbdc8','rm')
 label(25,94,'25 FPS',20,'#9eb5c1')
 for i,t in enumerate(['原片','第七版','第八版']):
  label(151+i*(w+7),94,t,25,'#d9ac95' if i==2 else '#c6dbe6')
 for i,n in enumerate(frames):
  top=123+i*(h+7)
  label(18,top+h//2-19,'%.2f s'%(n/25))
  label(18,top+h//2+19,'F%03d'%n,21,'#b6cad1')
  for j,k in enumerate(pics[n]):
   rgb=k[y1:y2,x1-950:x2-950,::-1]
   if enhance:rgb=np.clip((rgb.astype(np.float32)-216.)*3.3+163,0.,255.).astype(np.uint8)
   im.paste(Image.fromarray(rgb),(149+j*(w+7),top))
 im.save(dest/(file+'.jpg'),quality=96,subsampling=0)
times=[456,465,471,477,487,490,493,499]
sheet(times,'SkyInk_08','右上水墨',(1190,0,1920,296))
sheet(times,'SkyInk_08_detail','右上水墨 · 纹理检查',(1190,0,1920,296),True)
sheet([487,490,493,499],'Fringe_08','发梢、风痕和远处墨迹',(1020,0,1750,560))
sheet([446,449,452,456],'Transition_08','鞋靴淡出与发梢交接',(970,0,1650,560))
sheet([462,468,471,474,477,481,484,496],'Edge_08','右侧干笔与红痕',(1680,210,1920,560))
sheet([471,474,477,481,484,487,490],'Debris_08','底边碎笔与发梢',(1080,317,1460,560))
scores=[]
for n,arr in pics.items():
 t=exposure(n)
 active=[o for o in layers if o['name'].startswith('D08_') and o['keys'][0][0]<=n<=o['keys'][-1][0]]
 assert len(active)==len(list(shot.entries(t))),n
 for o in active:
  assert 'wind' not in o and o['z']<31.
  assert all(row[1:4]==o['keys'][0][1:4] and row[-1]==0 for row in o['keys'])
 for name,(l,b,r,e),z in shot.entries(t):
  p=np.stack(arr)[:,b:e,l-950:r-950,:].astype('float32')
  v=np.abs(p[1:]-p[0]).mean((1,2,3))
  scores.append([n,name,*v])
 for x in arr:
  assert x.shape==(560,970,3)
for name in ['Edge','Fragment','Chip']:
 subset=np.array([row[2:] for row in scores if row[1]==name])
 print(name,len(subset),'MAE v7 v8',subset.mean(0).round(2))
for j in range(3):
 channel=[]
 for n,arr in pics.items():
  if n<450:continue
  a=arr[j][:260,420:890].astype('float32')
  mask=arr[0][:260,420:890,1]<205
  channel.append((a[:,:,0]-a[:,:,1])[mask].mean())
 print('Blue minus green in original stroke footprints',j,round(float(np.mean(channel)),3))
print('Wrote CSV and six sheets.')
