"""Optical analysis of the local 25 fps source. Run from 'A Necessary Message'."""
from pathlib import Path
import cv2 as cv, numpy as np
D=Path(__file__).resolve().parent
SOURCE=D.parents[1]/"A Necessary Message.mp4"
QA=D/'review'
ART=D/'art'
for d in (QA,ART):d.mkdir(exist_ok=True)
cv.setNumThreads(2)
def grab(keys,gray=False):
    v=cv.VideoCapture(str(SOURCE))
    assert v.isOpened()
    v.set(1,min(keys))
    kset=set(keys)
    for n in range(min(keys),max(keys)+1):
        assert v.grab()
        if n not in kset:continue
        im=v.retrieve()[1][256:816].copy()
        yield n,(cv.cvtColor(im,cv.COLOR_BGR2GRAY) if gray else im)
    v.release()
def dump(name,im):
    if not cv.imwrite(str(QA/name),im,[cv.IMWRITE_JPEG_QUALITY,95]):raise IOError(name)
def thumb(im,n,w=592):
    u=cv.resize(im,(w,round(w*560/1920)),interpolation=cv.INTER_AREA)
    u=cv.copyMakeBorder(u,0,26,0,0,cv.BORDER_CONSTANT,value=(17,17,17))
    cv.putText(u,str(n),(8,u.shape[0]-7),0,.56,(175,223,249),1,cv.LINE_AA)
    return u
def showselection(times,prefix,w=592,cols=2,rows=6):
    buf=[thumb(im,n,w) for n,im in grab(times)]
    while len(buf)%cols:buf.append(np.zeros_like(buf[0]))
    for i in range(0,len(buf),rows*cols):
        block=buf[i:i+rows*cols]
        dump(prefix+str(i)+'.jpg',np.vstack([np.hstack(block[j:j+cols]) for j in range(0,len(block),cols)]))
def study():
    rows=[]
    prev=None
    for n,im in grab(range(600,850)):
        y=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if prev is None:prev=y
        d=cv.absdiff(y,prev)
        prev=y
        values=[n,y.mean(),y.std(),float((y>235).mean()),float((y<120).mean()),cv.mean(d)[0],float((d>20).mean()),d[:,870:1030].mean(),d[20:160,300:1440].mean()]
        rows.append(values)
    arr=np.array(rows)
    np.savetxt(str(QA/'timing.csv'),arr,delimiter=',',fmt='%.5f',header='frame,luma,std,white,dark,change,area,centre,upper')
    print('edges')
    for row in rows:
        if row[5]>.31 or row[6]>.00007:
            print('%d %.1f %.1f %4.2f %4.2f  %.2f %.2f  %.2f %.2f'%(row[0],*row[1:3],row[3]*100,row[4]*100,row[5],row[6]*100,*row[7:]))
if __name__=='__main__':study()
