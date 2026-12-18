"""Uninterrupted full frame pairs, motion and exposure checks."""
from board import *
import sys,csv
from Studio.layers import textures
FOLDER=BASE/'proof'
FOLDER.mkdir(exist_ok=True)
SELECT=[1898,1900,1903,1915,1921,1933,1947,1958,1961,
 1962,1971,1977,1988,1995,2006,2014,2016,2019,2028,2042,2050,
 2066,2075,2077,2094,2105,2113,2117,2134,2141,2145,2146]
GROUPS=[(1898,1961),(1962,1976),(1977,1994),(1995,2015),(2016,2076),
    (2077,2101),(2102,2116),(2117,2145),(2146,2146)]
def gray(f):
    return c.cvtColor(c.resize(f[132:948],(640,272),interpolation=c.INTER_AREA),c.COLOR_BGR2GRAY)
def quality(g,h):
    x=g.astype(np.float32)
    y=h.astype(np.float32)
    a=blur(x,1.5)
    b=blur(y,1.5)
    sig1=blur(x*x,1.5)-a*a
    sig2=blur(y*y,1.5)-b*b
    mix=blur(x*y,1.5)-a*b
    value=(2*a*b+6.5025)*(2*mix+58.5225)/((a*a+b*b+6.5025)*(sig1+sig2+58.5225))
    return float(value.mean())
def present(ref,rep,n):
    # Each frame has its entire 1920 x 1080 extent. The original is
    # placed above the reconstructed image without text or dividers.
    save(FOLDER/f'pair_{n}.jpg',np.vstack((ref,rep)))
def delta(a,b):return float(c.absdiff(a,b).mean())
def run():
    name='draft' if '--draft' in sys.argv else 'layers'
    timeline=show([name])
    previous=rep_last=ref_last=None
    rows=[]
    for n,ref in grab(range(START,END+1),crop=False):
        rep=timeline.render(n)
        a,b=gray(ref),gray(rep)
        assert rep.shape==ref.shape and rep.dtype==ref.dtype
        if previous is not None and n in HOLDS:
            assert np.array_equal(rep,previous),('hold mismatch',n,delta(rep,previous))
        active=delta(rep[132:948],ref[132:948])
        overall=delta(rep,ref)
        rim=(delta(rep[:132],ref[:132])+delta(rep[948:],ref[948:]))*.5
        centre=delta(rep[231:863,560:1392],ref[231:863,560:1392])
        row=[n,overall,active,rim,centre,quality(a,b),float(a.mean()),float(b.mean()),
             delta(a,ref_last) if ref_last is not None else 0.,delta(b,rep_last) if rep_last is not None else 0.]
        rows.append(row)
        if n in SELECT:present(ref,rep,n)
        if n%10==0:print('review',n,'active',round(active,2),'similarity',round(row[5],4),flush=True)
        previous,rep_last,ref_last=rep,b,a
    data=np.asarray(rows)
    names='frame,mae_full,mae_active,mae_rim,mae_centre,ssim_gray640,reference_luma,render_luma,reference_motion,render_motion'
    np.savetxt(FOLDER/'frames.csv',data,delimiter=',',fmt='%.5f',header=names,comments='')
    report=[]
    for start,end in GROUPS+[(START,END)]:
        group=data[(data[:,0]>=start)&(data[:,0]<=end)]
        means=group[:,1:].mean(0)
        bad=group[np.argmax(group[:,2])]
        report.append([start,end,*means,bad[0],bad[2]])
        print('range',start,end,'metrics',means.round(3),'worst',int(bad[0]),round(bad[2],2),flush=True)
    np.savetxt(FOLDER/'ranges.csv',np.float64(report),delimiter=',',fmt='%.5f',header='start,end,'+
      names.split(',',1)[1]+',peak_frame,peak_mae_active',comments='')
if __name__=='__main__':run()
