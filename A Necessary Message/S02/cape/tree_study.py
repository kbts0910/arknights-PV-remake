from pathlib import Path
import cv2 as cv
import numpy as np
from poses import POSES
ROOT=Path(__file__).resolve().parent
PROJ=ROOT.parents[1]
v=cv.VideoCapture(str(PROJ/'A Necessary Message.mp4'))
v.set(1,499)
all=[]
for n in range(499,585):
    assert v.grab()
    if n not in POSES+[499]:continue
    f=v.retrieve()[1][256:816]
    rgb=f[:500,:440].copy()
    if n==499:first=f[:220,145:275,1].copy()
    cor=cv.matchTemplate(f[:245,:450,1],first,cv.TM_CCOEFF_NORMED)
    _,val,_,(x,y)=cv.minMaxLoc(cor)
    proj=round((490-n)*2.22)
    print(n,round(val,2),x-145,y,proj)
    cv.line(rgb,(round(210-2*(n-499)),0),(round(210-2*(n-499)),500),(20,75,200),1)
    cv.putText(rgb,str(n),(5,35),cv.FONT_HERSHEY_SIMPLEX,1,(20,75,200),2)
    all.append(rgb)
for i in range(0,len(all),8):
    batch=all[i:i+8]
    while len(batch)<8:batch.append(np.full_like(batch[0],222))
    cv.imwrite(str(ROOT/'study'/f'tree{i}.jpg'),np.vstack([np.hstack(batch[:4]),np.hstack(batch[4:])]))
