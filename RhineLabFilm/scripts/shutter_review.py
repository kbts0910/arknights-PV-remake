"""Compare ungraded Cycles samples captured with and without shutter integration."""
from pathlib import Path
import os
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parents[1])
def banner(text,height=50,size=21):
 im=Image.new('RGB',(1280,height),(26,28,29));d=ImageDraw.Draw(im)
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
 for i,t in enumerate(text):d.text((20+640*i,9),t,font=font,fill=('#e4e1dc' if i==0 else '#ffbc6e'))
 return np.asarray(im)[:,:,::-1]
rows=[banner(['关闭运动模糊','开启运动模糊'])]
# Identical native-resolution crops. Keep DOF, sample count and camera keys fixed.
for f,name,x,y in [(680,'入场横移',540,380),(695,'阵列起伏',560,280),(739,'回传',435,416),
                   (831,'竖直抽取',330,480),(965,'镜头转向',486,225)]:
 pair=[]
 for folder in ['instant','stage']:
  im=cv2.imread(f'cache/{folder}/{f:04d}.png')
  assert im is not None and im.shape[:2]==(1080,1920)
  pair.append(im[y:y+248,x:x+640])
 diff=cv2.absdiff(*pair)
 print(f,round(diff.mean(),3),int(diff.max()))
 rows.extend([banner([f'F {f:04d}    /    {name}'],42,17),np.hstack(pair)])
Path('review').mkdir(exist_ok=True)
cv2.imwrite('review/Shutter.png',np.vstack(rows))
