"""Halation reflected from the powdered lettering onto the tent.
Intensity is driven by the white plates, never by a crop of the video.
"""
from painter import *
from rig import *
from Studio.layers import state
def bloom(camera):
    for row in initial(BASE/'rubbing.json'):
        _,tag,time=row['name'].split('_')
        n=int(time)
        x,y,s,opacity,angle=state(row['keys'],n)
        assert s==1. and angle==0.
        ink=P(read(ROOT/row['file'])[:,:,3])/255.
        h,w=ink.shape
        # The lamps respond to total optical energy, including the fine
        # dots at the bottom of the word. Blur at reduced resolution.
        g=4
        pad=20*g
        iw,ih=(w+g-1)//g,(h+g-1)//g
        block=np.zeros((ih*g+2*pad,iw*g+2*pad),np.float32)
        block[pad:pad+h,pad:pad+w]=ink
        down=c.resize(block,None,fx=1./g,fy=1./g,interpolation=c.INTER_AREA)
        body=blur(down,2.8)
        glow=blur(down,7.8)
        light=.146*body+.176*glow
        if tag=='strength':light*=1.08
        shade=[177.,202.,252.]
        source=encode(shade,light)
        keys=box(n,end_at(n),x-pad+1.5,y+256.-pad+1.5,1.,g)
        camera.put('halo_'+tag+'_'+time,102,source,keys)
def spot(ww,hh,x,y,a,b,angle=0.,exponent=2.):
    u,v=coords(hh,ww)
    cs=np.cos(np.deg2rad(angle));sn=np.sin(np.deg2rad(angle))
    p=((u-x)*cs-(v-y)*sn)/a
    q=((u-x)*sn+(v-y)*cs)/b
    return np.exp(-(np.abs(p)**exponent+np.abs(q)**exponent))
def side(cam):
    # Front-filter streaks from the upper and lower words. Their falloff
    # travels upward while the underlying panel moves down.
    x,y=coords(414,963)
    mask=smooth((x-132.)/253.)
    chilly=mask*smooth((x-340.)/500.)*.129*spot(963,414,927,179,495,128)
    cam.hold('window_ice',79,encode([172.,72.,31.],chilly),2959,2959,957,-19)
    first=.038*mask*spot(963,414,670,179,498,56)
    top=.055*mask*spot(963,414,824,180,371,31)
    cam.put('window_topline',80,encode([211.,203.,247.],first+top),[
        [2960,957,126,1,.86,0],[2968,957,100,1,1.,0],[2990,957,85,1,.75,0],
        [3035,957,3,1,.77,0],[3061,957,-13,1,1.,0]])
    clips=mask*spot(963,414,840,178,573,93)
    cam.hold('window_well',80,encode([143.,52.,12.],clips*.057),2959,2971,957,541)
    amber=.147*spot(963,414,878,183,208,89,2.4,2.2)
    green=.089*spot(963,414,511,189,253,102,1.9,2.6)
    line=.032*spot(963,414,677,201,376,34)
    keys=[[2972,957,622,1,.92,0],[2980,957,619,1,1.,0],[2996,957,603,1,.99,0],
        [3016,957,580,1,.96,0],[3033,957,550,1,1.,0],[3061,957,522,1,.94,0]]
    cam.put('window_warm',80,encode([198.,197.,250.],amber*mask),keys)
    cam.put('window_cyan',80,encode([166.,192.,173.],(green+line)*mask),keys)
def flare(cam):
    # Two local reflections flank the envelope. They stay in the same
    # velocity field as the faster sweeps, including all held exposures.
    for name,center,t,u,v,level,factors in [
            ('crease',2957,705,411,109,.41,{2869:.6,2882:.54,2900:.3,2919:.62,2937:.72,2957:.91}),
            ('palm',2957,771,509,97,.26,{2869:.66,2895:.85,2917:.91,2942:.75,2957:.55}),
            ('punctum',2957,684,504,93,.32,{2869:.5,2888:.61,2915:.94,2937:.88,2957:1.}),
            ('third',2957,959,546,74,.16,{2869:.59,2897:.71,2920:.98,2947:1.,2957:.8})]:
        h=38 if name=='crease' else 17 if name in ('punctum','palm') else 53
        shape=spot(292,230,146,115,v*.66,h,30.,2.45)
        keys=[]
        for n in sorted(set(ends(0))|set(factors)):
            d=tick(n)-tick(center)
            keys.append([n,t-d*6.88-146,u+d*3.89-115+132,1.,nmap(n,factors),0.])
        cam.put('flash_'+name,70,encode([211,229,208],shape*level),keys)
def main():
    camera=Board();bloom(camera);camera.marked('halo')
    rig=Board();flare(rig);side(rig);rig.marked('aura')
    print('luminous exposures',len(camera.layers),len(rig.layers))
if __name__=='__main__':main()
