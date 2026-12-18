"""Build independent thumbnails of the two viewports and the two title bars."""
import json, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import cv2 as cv
from letterbox import RAILS, record
from layout import *
from captions import NOTES

CHECK=CACHE/'check'
cv.setNumThreads(1)

def capture(f):
    data=record(f)
    gate=np.array(data['gate'])
    camera=np.array(data['camera'])
    assert gate.shape==(4,2) and gate.min()>.05 and gate.max()<.95
    assert camera.min()>.10 and camera.max()<.90
    jpg=cv.imread(str(WORK/f'{f:04d}.jpg'),cv.IMREAD_REDUCED_COLOR_4)
    band=cv.imread(str(RAILS/f'{f:04d}.png'))
    assert jpg.shape==(PH//4,PW//2,3) and band.shape==(BAND*2,3840,3)
    luma=np.array([[.0722,.7152,.2126]],dtype='f')
    return data,cv.transform(jpg,luma),cv.transform(cv.resize(band,(960,BAND//2),interpolation=cv.INTER_AREA),luma)

def main():
    CHECK.mkdir(exist_ok=True,parents=True)
    cache=CHECK/'expected.npy'
    (CHECK/'views.json').unlink(missing_ok=True)
    array=np.lib.format.open_memmap(cache,'w+',np.uint8,(DURATION,288,960))
    data=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for start in range(0,DURATION,100):
            for i,(d,j,b) in enumerate(pool.map(capture,range(start,min(DURATION,start+100))),start):
                array[i,:36]=b
                array[i,36:,:896]=j
                data.append(d)
            if start%1000==0:print('views',start,flush=True)
    array.flush()
    result=dict(count=len(data),notes=len(NOTES),shortest_note_frames=min(z-a+1 for a,z,line in NOTES),
                gate_range=[float(x) for x in (np.min([d['gate'] for d in data]),np.max([d['gate'] for d in data]))],
                camera_range=[float(x) for x in (np.min([d['camera'] for d in data]),np.max([d['camera'] for d in data]))],
                frames_with_no_solid_geometry=[d['f'] for d in data if not d['bodies']])
    (CHECK/'views.json').write_text(json.dumps(result,indent=2),'utf8')
    print(result)
if __name__=='__main__':main()
