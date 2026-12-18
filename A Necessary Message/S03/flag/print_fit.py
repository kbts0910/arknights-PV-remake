"""Compare the independent lettering plates against the timed study."""
from board import *
from Studio.layers import textures
import csv
def run():
    t=Scene(['S03/flag/type.json'])
    dest=BASE/'review'
    out=[]
    for n,f in grab(range(1222,1326),crop=False):
        src=f[132:948,:,1].astype(np.float32)
        for layer,state in t.byframe[n]:
            label=layer['name']
            if not label.startswith(('lead_GroundOn','lead_GroundWhite','lead_GroundSpark','lead_GroundEcho','word_',
                          'line_','burst_','blackletter_','arc')):continue
            x,y,s,a,r=state
            assert s==1. and r==0.
            plate=textures.get(layer['file'])
            x,y=round(x),round(y+124)
            h,w=plate.shape[:2]
            giant=label.startswith('blackletter')
            extra=52 if giant else 6
            # Include a 56-pixel quiet margin when checking oversized text.
            x0=max(x,extra)
            y0=max(y,extra)
            x1=min(x+w,1920-extra)
            y1=min(y+h,816-extra)
            if x1-x0<36 or y1-y0<20:continue
            target=plate[y0-y:y1-y,x0-x:x1-x,3].astype(np.float32)
            roi=src[y0-extra:y1+extra,x0-extra:x1+extra]
            if giant:
                # Strong grey type, excluding white print and the pole.
                reference=unit((roi-16.)/43.)*smooth((116.-roi)/24.)
            else:
                reference=unit((roi-52.)/188.)
            response=c.matchTemplate(reference,target,c.TM_CCOEFF_NORMED)
            _,peak,_,(xx,yy)=c.minMaxLoc(response)
            initial=response[extra,extra]
            def subpixel(pos,axis,idx):
                if pos==0 or pos+1==len(axis):return 0.
                l,m,r=axis[pos-1:pos+2]
                return float(np.clip((l-r)/max(1e-5,2*(2*m-l-r)),-.5,.5))
            subx=-subpixel(xx,response[yy],0)
            suby=-subpixel(yy,response[:,xx],1)
            out.append([n,label,round(initial,4),round(peak,4),xx-extra,yy-extra,round(xx-extra+subx,3),round(yy-extra+suby,3)])
    dest.mkdir(exist_ok=True)
    with (dest/'print_fit.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(('frame','layer','initial','peak','dx','dy','dx_fraction','dy_fraction'))
        w.writerows(out)
    for label in sorted({r[1] for r in out}):
        a=np.array([r[2:] for r in out if r[1]==label])
        if len(a)==1:continue
        print(label,len(a),a.mean(0).round(3),flush=True)
if __name__=='__main__':run()