"""Side-by-side crops read from the original, v3 and v4 exports. Full views are in Full_Comparison.mp4."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2 as cv
from adjust4 import motion
cv.setNumThreads(2)
refs=['../A Necessary Message.mp4','v3/Snowfield_01.mp4','Snowfield_01.mp4']
cuts=[81,87,96,102,106,118,140,149,152,249,256,268,274,287,299,315,321,328]
frames={}
for f in refs:
 v=cv.VideoCapture(f)
 assert v.isOpened()
 for n in range(cuts[-1]+1):
  assert v.grab()
  if n not in cuts:continue
  im=v.retrieve()[1]
  if n<222:
   x=int(motion(n)[0]-84)
   y=int(motion(n)[1]-66+256)
   im=im[y:y+152,x:x+177]
  else:
   x=round(1034.8+1.675*(n-230))-122
   y=round(202.8-.538*(n-230))+211
   im=im[y:y+191,x:x+220]
  frames.setdefault(n,[]).append(Image.fromarray(im[:,:,::-1]))
 v.release()
def page(seq,title,f):
 w,h=frames[seq[0]][0].size
 out=Image.new('RGB',(w*6+150,(2*h+6)*len(seq)+96),'#161b20')
 d=ImageDraw.Draw(out)
 def txt(x,y,s,size=22,col='#f4f7fb'):
  d.text((x,y),s,fill=col,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),anchor='lm')
 txt(19,26,title,23)
 txt(20,65,'时间 / 帧',18,'#abb9c9')
 for j,z in enumerate(['原片','第三版','第四版']):
  txt(135+j*(2*w+6),65,z,20,['#abb9c9','#abb9c9','#efa990'][j])
 for i,n in enumerate(seq):
  y=92+i*(h*2+6)
  txt(18,y+h-18,'%.2f s'%(n/25),22)
  txt(19,y+h+17,'F%03d'%n,19,'#abb9c9')
  for j,a in enumerate(frames[n]):
   out.paste(a.resize((2*w,2*h),Image.Resampling.BICUBIC),(135+j*(2*w+6),y))
 out.save('review/'+f+'.jpg',quality=96,subsampling=0)
page(cuts[:9],'剑及周围笔触    /    原始亮度，局部放大 2 倍','Hilt_04')
page(cuts[9:],'衣摆与落脚    /    原始亮度，局部放大 2 倍','Walk_04')
