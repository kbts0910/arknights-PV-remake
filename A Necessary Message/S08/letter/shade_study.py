"""Colour falloff and light-leak study."""
from painter import *
from rig import *
CAMS=['page','portrait','gate','type','rubbing','flecks','sweeps']
FRAMES=[2876,2887,2903,2915,2930,2946,2957,2958,2959,2965,2970,2972,2980,
        2985,2994,3007,3020,3035,3047,3055,3061]
def report(names=CAMS,frame_numbers=FRAMES,mode='flow'):
    scene=show(names)
    fields=[]
    rows=[]
    folder=STUDY/mode
    folder.mkdir(exist_ok=True)
    for n,src in grab(frame_numbers,crop=False):
        f=src[132:948]
        emu=scene.render(n)[132:948]
        diff=P(f)-P(emu)
        coarse=c.resize(diff,(24,12),interpolation=c.INTER_AREA)
        fields.append(coarse)
        scaled=c.resize(diff,(800,340),interpolation=c.INTER_AREA)
        sheet=u8(scaled*3.2+78.)
        save(folder/f'delta_{n}.jpg',sheet)
        row=[n,float(abs(diff).mean()),float(abs(diff[:,:800]).mean()),float(abs(diff[:,800:1280]).mean()),
                float(abs(diff[:,1280:]).mean()),float(abs(diff[120:569,859:1126]).mean())]
        rows.append(row)
        glow=diff[530:740,1530:]
        print(n,np.round(row[1:],2),'color',np.round(diff.mean((0,1)),1),'rim',np.round(glow.mean((0,1)),2),flush=True)
    np.save(folder/'color.npy',np.asarray(fields))
    np.savetxt(folder/'measures.csv',np.asarray(rows),fmt='%.3f',delimiter=',')
if __name__=='__main__':report()
