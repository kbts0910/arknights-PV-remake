"""Independent upper / lower aperture glow.
The parent transition lives above all scenic elements. Match the burn's
peripheral light without carrying any full-frame wipe into the painting.
"""
from painter import *
def borders(cam):
    # The thin optical bleed beyond the gate is separate from the scenery.
    # Sample only time-varying illumination at the margin of the image.
    instants=[2869,2870,2871,2872,2873,2874,2875,2876,2879,2885,2893,2900,2913,2924,
      2936,2948,2957,2958,2959,2960,2964,2970,2976,2984,2991,3001,3010,3018,3026,3037,3049,3061]
    cam.hold('aperture_ground',1,np.full((1080,1920,3),(9,8,8),np.uint8),START,END)
    # Mask off extraneous coverage when the parallax rig crosses the gate.
    edge=np.full((132,1920,3),(9,8,8),np.uint8)
    cam.hold('gate_top',136.,edge,START,END,0,0)
    cam.hold('gate_bottom',136.,edge,START,END,0,948)
    for n,img in grab(instants,crop=False):
        i=instants.index(n)
        for low,slot in [(False,'top'),(True,'bottom')]:
            near=(img[948:1032] if low else img[48:132][::-1]).astype(np.float32)
            sky=np.asarray([8.,8.,8.],np.float32)
            base=near[1:9].mean(0)-sky
            base=c.resize(c.resize(base[None],(128,1),interpolation=c.INTER_AREA),(1920,1),interpolation=c.INTER_CUBIC)
            sample=base[0]
            g=near[:,:,1].mean(1)
            start=sample[:,1].mean()
            beta=np.arange(84,dtype=np.float32)
            width=17.5 if start>11. else 14.
            fraction=np.exp(-np.power(np.maximum(0.,beta-2.)/width,1.34))
            measured=unit((g-8.)/max(.12,start))
            decay=unit(.63*measured+.37*fraction)
            color=u8(sky[None,None]+sample[None]*decay[:,None,None])
            if not low:color=color[::-1].copy()
            ypos=948 if low else 48
            keys=[]
            if i>0:keys.append([instants[i-1],0,ypos,1.,0.,0.])
            keys.append([n,0,ypos,1.,1.,0.])
            if i<len(instants)-1:keys.append([instants[i+1],0,ypos,1.,1.,0.])
            cam.put(f'leak_{slot}_{n}',137.,color,keys)
def main():
    sky=Board()
    borders(sky)
    sky.marked('gate')
if __name__=='__main__':main()
