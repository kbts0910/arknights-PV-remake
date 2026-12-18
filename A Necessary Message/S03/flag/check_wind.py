"""Exercise the flag controls without touching wind.json or published animation."""
from copy import deepcopy
from surface import *
from Studio.layers import over

def render_material(n,settings):
    target=Pose(n,settings)
    part1=paint(target,settings,False)
    part2=paint(target,settings,True)
    dst=np.full((816,1920,3),(23,18,17),np.uint8)
    over(dst[:,CUT:],part1)
    over(dst[:,CUT:CUT+part2.shape[1]],part2)
    return dst,part1,part2
def run():
    home=BASE/'review'
    home.mkdir(exist_ok=True)
    original=wind()
    trial=deepcopy(original)
    trial['wind_gain']=2.2
    trial['tail']=[[1222,-43.,11.,4.7],[1325,-43.,11.,4.7]]
    trial['fold_xy']=[[1222,-8.,-13.,7.],[1325,-8.,-13.,7.]]
    splash=[]
    measures=[]
    for n in (1247,1268,1286,1298):
        a=Pose(n,original)
        b=Pose(n,trial)
        assert abs(a.kx-b.kx)<.001 and abs(a.knot-b.knot)<.001
        scene1,fly1,partial1=render_material(n,original)
        scene2,fly2,partial2=render_material(n,trial)
        assert c.absdiff(fly1,fly2).mean()>.25
        assert c.absdiff(partial1,partial2).mean()>.25
        ref=scene1[:,:CUT]
        assert c.absdiff(ref,scene2[:,:CUT]).max()==0
        # Illustrator's rehearsal sheet: two complete active views.
        both=np.hstack([scene1,scene2])
        pair=c.resize(both,(1824,388),interpolation=c.INTER_AREA)
        sign=np.full((28,1824,3),22,np.uint8)
        c.putText(sign,'F%d    Released cloth (left)    /    Raised fly test (right)'%n,(12,20),c.FONT_HERSHEY_SIMPLEX,.54,(200,207,209),1,c.LINE_AA)
        splash.append(np.vstack((sign,pair)))
        measures.append([n,float(a.kx),float(a.knot),float(b.kx-a.kx),
                         float(b.knot-a.knot),float(b.rise-a.rise),
                         float(b.top[-1]-a.top[-1]),float(b.base[-1]-a.base[-1])])
    assert original==wind()
    save(home/'control_check.jpg',np.vstack(splash))
    np.savetxt(home/'control_check.csv',np.asarray(measures),delimiter=',',fmt='%.4f',
       header='frame,knot_x,knot_y,anchor_dx,anchor_dy,fold_dy,fly_upper_dy,fly_lower_dy',comments='')
    print('Wind controls verified across',len(measures),'poses.')
if __name__=='__main__':run()
