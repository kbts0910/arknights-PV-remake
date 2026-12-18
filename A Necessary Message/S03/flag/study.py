"""Measure exposure holds, separate page cuts and locate lettering from elapsed frames."""
from pathlib import Path
import sys
OUT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(OUT.parents[1]))
from Studio.source import grab,save,fit,np,c
def study():
    home=OUT/'study'
    prev=None
    data=[]
    batch=[]
    raw=home/'keys'
    for n,full in grab(range(1220,1331),crop=False):
        f=full[132:948]
        g=f[:,:,1].copy()
        red=c.subtract(f[:,:,2],f[:,:,0])
        q=(red>=24)
        ink=(g<53)&(red<14)
        if prev is None:prev=f.copy()
        d=c.absdiff(prev,f)
        prev=f.copy()
        row=[n,d.mean(),(d>28).mean()*100,g.mean(),red.mean(),100*q.mean(),100*ink.mean(),d[:,:420].mean(),d[:,420:1250].mean(),d[:,1250:].mean()]
        data.append(row)
        if n>1220 and n<1328 and d.mean()<.42 and n not in (1221,1222,1326):continue
        im=fit(f,.25)
        strip=np.full((25,480,3),20,np.uint8)
        c.putText(strip,'F%d  Delta %.2f  R %.1f%%'%(n,row[1],row[5]),(7,19),c.FONT_HERSHEY_SIMPLEX,.52,(219,219,219),1,c.LINE_AA)
        batch.append(np.vstack([im,strip]))
        if n%6 in (0,3) or n in (1220,1221,1222,1325,1326,1327):save(raw/f'F{n}.jpg',f)
    np.savetxt(home/'cadence.csv',np.asarray(data),delimiter=',',fmt='%.4f',header='frame,delta,high,G,chroma,red,ink,Dleft,Dcenter,Dright')
    print(len(batch))
    for i in range(0,len(batch),18):
        pt=batch[i:i+18]
        while len(pt)%3:pt.append(np.zeros_like(pt[0]))
        coll=np.vstack([np.hstack(pt[k:k+3]) for k in range(0,len(pt),3)])
        save(home/f'key{i:03}.jpg',coll)
if __name__=='__main__':study()
