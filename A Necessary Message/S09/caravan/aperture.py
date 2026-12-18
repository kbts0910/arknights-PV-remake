"""Optical aperture. At F3508 the reference replaces the outer bleed by
black, retaining two live rows on either side. Both gates are independent
of the projected scenery.
"""
from painter import *
def light(fr,up,n):
    if n>=3508:
        q=fr[130:132] if up else fr[948:950]
        a=c.resize(q,(160,2),interpolation=c.INTER_AREA)
        return c.resize(a,(1920,2),interpolation=c.INTER_CUBIC)
    q=fr[52:132][::-1] if up else fr[948:1028]
    ground=P([8.,8.,8.])
    beam=P(q)-ground
    coarse=c.resize(beam,(104,20),interpolation=c.INTER_AREA)
    amp=c.resize(coarse,(1920,80),interpolation=c.INTER_CUBIC)
    measured=beam.mean(1)
    expected=amp.mean(1)
    lamp=amp+ground+(measured-expected)[:,None,:]
    return u8(lamp[::-1] if up else lamp)
def aperture():
    cam=Board()
    cam.hold('flat',1,np.full((1080,1920,3),8,np.uint8),3400,3548)
    for a,b,k in [(3400,3507,8),(3508,3548,0)]:
        for slot in ('top','bottom'):
            offset=0 if slot=='top' else 948
            base=np.full((132,1920,3),k,np.uint8)
            cam.hold(f'hold_{a}_{slot}',134,base,a,b,0,offset)
    exposures=[3400,3401,3402,3404,3407,3411,3416,3421,3426,3430,
         3432,3434,3435,3436,3437,3439,3442,3446,3451,3455,3460,
         3466,3471,3476,3479,3481,3483,3484,*range(3485,3549)]
    selected=[n for n in exposures if n not in HOLDS]
    for n,frame in grab(selected,crop=False):
        index=selected.index(n)
        stop=selected[index+1]-1 if n<END else n
        for up,slot in ((True,'top'),(False,'bottom')):
            values=light(frame,up,n)
            y=132-values.shape[0] if up else 948
            keys=[]
            if n<3485 and n not in (3400,3436):
                prev=selected[index-1]
                keys.append([prev,0,y,1.,0.,0.])
            keys.append([n,0,y,1.,1.,0.])
            if n<3485 and n not in (3435,3484):stop=selected[index+1]
            if stop>n:keys.append([stop,0,y,1.,1.,0.])
            cam.put(f'leak_{slot}_{n}',135,values,keys)
    cam.marked('gate')
if __name__=='__main__':aperture()
