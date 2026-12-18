"""Check the regional music track at all chapter and cut boundaries."""
from Studio.check import *
import csv
def run():
    a=music(SOURCE).astype(np.float32)
    offsets=sorted(set([*CUTSHEET[:-1],*FRAMES[1:-1]]))
    with (Q/'music_at_cuts.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['file','frame','seconds','reference_rms','delay_ms','correlation'])
        for p in (WATCH/'Remake.mp4',WATCH/'Full_Comparison.mp4',WATCH/'Score.wav'):
            b=music(p).astype(np.float32)
            stats=[]
            for frame in offsets:
                i=frame*480
                clip=a[i-6000:i+6000]
                band=b[i-6240:i+6240]
                rms=float(np.sqrt(np.mean(clip*clip)))
                if rms<5:
                    w.writerow([p.name,frame,frame/25,rms,'','']);continue
                score=c.matchTemplate(band[None,:],clip[None,:],c.TM_CCORR_NORMED)[0]
                lag=(score.argmax()-240)/12
                stats.append([abs(lag),score.max()])
                w.writerow([p.name,frame,frame/25,round(rms,3),round(float(lag),4),round(float(score.max()),6)])
            print(p.name,len(stats),'out of',len(offsets),'max lag ms',max(s[0] for s in stats),'min correlation',min(s[1] for s in stats),flush=True)
if __name__=='__main__':run()