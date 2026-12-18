"""Sample decoded 1080p frames from three independent players for final inspection."""
from Studio.check import *
import csv
from PIL import Image,ImageDraw,ImageFont
from math import log10
def run():
    out=Q/'stills'
    out.mkdir(exist_ok=True)
    cases=[96,309,362,487,490,500,822,1106,1588,1963,2444,2855,3044,3502,3881,4085,4518,4875,5077,5472]
    cap=[c.VideoCapture(str(f),c.CAP_FFMPEG,[c.CAP_PROP_N_THREADS,3]) for f in [SOURCE,WATCH/'Remake.mp4',WATCH/'Full_Comparison.mp4']]
    assert all(z.isOpened() for z in cap)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',28)
    with (Q/'native.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['frame','ref_vs_top_mae','render_vs_bottom_mae','ref_vs_top_psnr','render_vs_bottom_psnr'])
        for n in cases:
            x=[]
            for z in cap:
                z.set(c.CAP_PROP_POS_FRAMES,n)
                ok,a=z.read()
                assert ok and int(z.get(c.CAP_PROP_POS_FRAMES))==n+1
                x.append(a)
            src,render,both=x
            assert src.shape==render.shape==(1080,1920,3) and both.shape==(2304,1920,3)
            pairs=[(src,both[72:1152]),(render,both[1224:2304])]
            ma=[float(c.absdiff(u,v).mean()) for u,v in pairs]
            ps=[float(c.PSNR(u,v)) for u,v in pairs]
            w.writerow([n,*ma,*ps]);f.flush()
            print(n, [round(a,4) for a in ma],[round(a,2) for a in ps],flush=True)
            header=Image.new('RGB',(3840,75),(27,29,32))
            pen=ImageDraw.Draw(header)
            for i,(l,col) in enumerate([('原片','#97acb9'),('复刻 09','#edaa72')]):
                x0=i*1920+28
                pen.rectangle((x0,20,x0+5,55),fill=col)
                pen.text((x0+22,15),f'{l}      /      F{n:04}      /      {n/25:.2f} s',font=font,fill='#efefed')
            body=np.vstack([np.array(header)[:,:,::-1],np.hstack([src,render])])
            assert c.imwrite(str(out/f'F{n:04d}.png'),body,[c.IMWRITE_PNG_COMPRESSION,2])
    for z in cap:z.release()
    print('Completed',len(cases),flush=True)
if __name__=='__main__':run()