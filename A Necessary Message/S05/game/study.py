"""Full-frame contact sheets, duplicate exposures and illumination changes."""
from board import *
STUDY=BASE/'study'
KEYS=STUDY/'keys'
def main():
    STUDY.mkdir(exist_ok=True)
    KEYS.mkdir(exist_ok=True)
    rows=[]
    plates=[]
    prev=None
    last=None
    now=[]
    keep={1897,1898,1899,1900,2074,2075,2076,2077,2078,2079,2080,2144,2145,2146,2147}
    for n,f in grab(range(START-1,END+2),crop=False):
        lo=c.resize(f,(480,270),interpolation=c.INTER_AREA)
        B,G,R=c.split(lo.astype(np.float32))
        d=c.absdiff(lo,prev) if prev is not None else np.zeros_like(lo)
        zones=[float(q.mean()) for q in [G[:32],G[32:238],G[238:],G[:,:115],G[:,365:]]]
        diff=float(d.mean())
        ma=float(d.max())
        pchanged=float((d>24).mean()*100)
        peak=float((G>175.).mean()*100)
        row=[n,diff,ma,pchanged,peak,float((R-B>32.).mean()*100),float(B.mean()),float(G.mean()),float(R.mean()),*zones]
        rows.append(row)
        if n in keep or n%5==0 or diff>21.:save(KEYS/f'F{n}.jpg',f)
        if n in keep or n%5==0 or diff>21.:
            title=np.full((23,480,3),(29,27,26),np.uint8)
            label='F%d    delta %.2f     top %.1f    base %.1f'%(n,diff,zones[0],zones[2])
            c.putText(title,label,(4,17),c.FONT_HERSHEY_SIMPLEX,.45,(183,202,226),1,c.LINE_AA)
            plates.append(np.vstack([title,lo]))
            now.append(n)
            if len(plates)==12:
                p=np.vstack([np.hstack(plates[i:i+3]) for i in range(0,12,3)])
                save(STUDY/f'contact_{now[0]}.jpg',p)
                plates.clear()
                now.clear()
        if n>START-1 and (diff>17. or diff<.25):print(n,diff,ma,flush=True)
        prev=lo
    if plates:
        while len(plates)%3:plates.append(np.zeros_like(plates[0]))
        save(STUDY/f'contact_{now[0]}.jpg',np.vstack([np.hstack(plates[i:i+3]) for i in range(0,len(plates),3)]))
    np.savetxt(STUDY/'motion.csv',np.asarray(rows),delimiter=',',fmt='%.5f',comments='',
      header='frame,change,peak_change,changed_pct,bright_pct,red_pct,B,G,R,top,middle,base,left,right')
if __name__=='__main__':main()
