"""Measure the mirrored flames without using the chessboard as a motion source."""
from board import *
def sides(im):
    return im[132:948,:310],im[132:948,1610:][:,::-1]
def relief(a):
    p=a[:,:,1].astype(np.float32)
    v=blur(p,1.8)-blur(p,15.8)
    return np.minimum(71.,np.maximum(v-2.,0.))
def drift():
    start=None
    records=[]
    for n,f in grab(range(1898,2016),crop=False):
        row=[n]
        for i,q in enumerate(sides(f)):
            r=relief(q)
            if start is None:start=r
            current=c.copyMakeBorder(r,165,165,24,24,c.BORDER_CONSTANT)
            score=c.matchTemplate(current,start,c.TM_CCORR_NORMED)
            _,peak,_,(x,y)=c.minMaxLoc(score)
            row.extend([x-24,y-165,peak])
        records.append(row)
    np.savetxt(BASE/'study'/'ornament.csv',np.asarray(records),fmt='%.5f',delimiter=',')
    for r in records[::5]:print(r[0],r[1],r[2],round(r[3],3),r[4],r[5],round(r[6],3))
if __name__=='__main__':drift()
