import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent),str(D.parents[1]/'.tools')]
from scan import *
f=next(readframes(100,101))[1]
mask=np.zeros((560,1920),np.uint8)
sub=f[226:347,850:1070]
mask[226:347,850:1070]=np.where((sub[:,:,1]<125)|(sub[:,:,2].astype(float)-sub[:,:,1]>12),255,0)
f=c.inpaint(f,c.dilate(mask,np.ones((7,7),np.uint8)),5,c.INPAINT_NS)
tex=c.imread(str(D/'ridge.png'),-1)
dx,dy,s,a=json.loads((D/'fit.json').read_text())["100"]
y,x=np.mgrid[183:380,807:1120].astype(np.float32)
patch=c.remap(f,x*s+dx,y*s+dy,c.INTER_CUBIC)
tex[353:550,1017:1330,:3]=patch
c.imwrite(str(D/'ridge.png'),tex,[c.IMWRITE_PNG_COMPRESSION,2])

