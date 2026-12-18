"""Optical exposure and specular stone edges. Drawn separately so the
slight pink flare and the cut to black can be retimed independently.
"""
from table import *
def flecks(cam):
    rnd=np.random.default_rng(1079)
    # A few of the glinting surfaces sit above the right edge of the rook.
    # Use a tiny bent line with a soft off-axis halo, projected from F2050.
    glints=[(1094,371,5.,27.,.94),(1109,358,7.,29.,.88),
       (1062,401,4.,-22.,.83),(1057,403,3.,33.,.76),
       (1081,433,2.,11.,.45),(1219,520,5.,-42.,.69),
       (888,528,4.,-42.,.91),(915,535,3.,24.,.73),
       (978,559,4.,-8.,.61),(1292,463,3.,-58.,.89),
       (694,419,3.,63.,.62),(501,347,2.,-29.,.5),
       (543,462,2.,0.,.45),(299,624,2.,-41.,.36)]
    for i,(x,y,d,tilt,power) in enumerate(glints):
        a,b=coords(19,19)
        a-=9
        b-=9
        contrast=np.maximum(0.,1.-abs(a-.09*b)/1.7)*smooth((.66*d-abs(b))/.8)
        halo=np.exp(-(a*a+b*b)/24.)
        local=encode([192.,229.,253.],unit(.95*contrast+.12*halo))
        keys=[]
        L=affine(tilt,1.)
        phase=rnd.random()*6.28
        for n in range(2016,2077):
            k=surface_at(n)
            uv=screen_points(k,P([x,y]))
            center=uv+P([.075*(uv[0]-x),.068*(uv[1]-y)])
            alpha=power*(.61+.35*np.cos((k-2049)*.084+phase))
            pos=center-L@P([9,9])
            keys.append([n,pos[0],pos[1]+132,1.,alpha,tilt])
        cam.put(f'stone_light_{i}',53.,local,keys,trim=False)
def end_light(cam):
    x,y=coords(316,908)
    warm=np.exp(-((x-614.)/193.)**2-((y-93.)/72.)**2)
    haze=np.exp(-((x-685.)/348.)**2-((y-123.)/124.)**2)
    warm=encode([125.,119.,157.],.39*warm+.18*haze)
    cam.put('reflection_dolly',154.,warm,[[2063,1012,132,1.,0.,0.],
      [2069,1012,132,1.,.19,0.],[2073,1012,132,1.,.58,0.],
      [2075,1012,132,1.,.99,0.],[2076,1012,132,1.,.99,0.]])
    x,y=coords()
    rim=np.exp(-((y-114.)/119.)**4)
    fog=np.exp(-((x-1720.)/409.)**2-((y-81.)/112.)**2)
    base=P([12.,11.,11.])+rim[:,:,None]*P([39.,28.,22.])
    base+=fog[:,:,None]*P([35.,42.,54.])
    smoke=np.exp(-((x-438.)/733.)**2-((y-416.)/93.)**2)
    base+=smoke[:,:,None]*P([11.,7.,7.])
    base+=field(422,(816,1920),94,24)[:,:,None]*1.13
    cam.hold('last_light',6.,u8(base),2146,2146,0,132,kind='jpg')
    flare=encode([210.,238.,252.],.12*np.exp(-((x-928.)/199.)**2-((y-318.)/88.)**2))
    cam.put('dust_bloom',108.,flare,[[2101,0,132,1.,0.,0.],[2104,0,132,1.,.31,0.],
        [2114,0,132,1.,.08,0.],[2117,0,132,1.,.33,0.],[2137,0,132,1.,.29,0.],[2145,0,132,1.,.42,0.]])
def main():
    cam=Board()
    flecks(cam)
    end_light(cam)
    cam.marked('lighting')
if __name__=='__main__':main()
