"""Dissolve variants of painted boot cels, with a softer cap and extended instep."""
import cv2 as cv
import numpy as np

def shape(name,src):
    frame=int(name.rsplit('_',1)[1])
    h,w=src.shape[:2]
    y,x=np.indices((h+135,w),dtype=np.float32)
    rng=np.random.default_rng(frame*277)
    def field(size):
        return cv.resize(rng.standard_normal((len(x)//size,w//size),dtype=np.float32),(w,len(x)),interpolation=cv.INTER_CUBIC)
    def ramp(a):
        v=np.clip(a,0.,1.)
        return v*v*(3.-2.*v)
    # Continue the shoe below the original 560 px artwork. Bend the outer
    # seam back under the sole, leaving the upper straps at their native scale.
    grain,brush,dry,chip=field(1),field(7),field(22),field(3)
    bend=ramp((y-480)/145.)
    u=x-17*bend+53*ramp((y-578.)/103.)
    if frame==446:u=x-17*bend+32*ramp((y-520.)/180.)
    v=np.interp(y,[0,491,536,579,617,695],[0,491,528,545,552,h-1]).astype('float32')
    rough=ramp((y-500)/150.)
    u+=rough*(1.5*dry+1.6*brush+chip*1.8)
    v+=rough*(3*dry+4*brush+3.7*chip)
    cel=cv.remap(src,u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101).astype('float32')
    # Strip the bright dry-brush fan that belonged to the *first* step cycle.
    # Preserve the metal tabs and the two white highlights on the upper strap.
    if frame in (449,452):
        limit=312 if frame==449 else 351
        guard=ramp((limit-x+5.*dry)/27.)*ramp((y-69)/73.)*ramp((359.-y)/92.)
        if frame==452:guard*=ramp((y-.64*x+67.)/41.)
        light=ramp((cel[:,:,1]-95.)/84.)
        a=ramp((cel[:,:,3]-21.)/88.)
        fresh=58.+10.*brush+17.*grain+6.*dry
        for ch,offset in enumerate([10.,0.,-5.]):
            cel[:,:,ch]+=(fresh+offset-cel[:,:,ch])*light*guard*a
        coverage=ramp((x-173+dry*10.+brush*5.)/22.)
        cel[:,:,3]*=1.-guard*(1.-coverage)
    # The top part of the departing boot has already washed into paper. Give
    # this region a torn edge without dimming the fine straps below it.
    edge=y + 8.*dry + 5.*brush + 2.*grain
    weight=.092+.908*ramp((edge-134.)/42.)
    if frame==452:weight=.10+.90*ramp((edge-140.)/43.)
    # Let the fine tips come through where the metal catches the light.
    edge_mark=ramp((x-(w-255.))/60.)
    weight=np.maximum(weight,edge_mark*(.47+.44*ramp((y-120.)/64.)))
    weight*=1.-.115*ramp((edge-392.)/245.)
    weight*=1.-.17*ramp((edge-578.)/76.)
    if frame==446:
        weight*=1.-.73*ramp((edge-531.)/112.)*ramp((303.-x)/43.)
    if frame==449:
        # The strap in this drawing disappears before the bottom edge.
        weight*=1.-.99*ramp((edge-549.)/54.)*ramp((325.-x)/52.)
    weight*=np.clip(1.086+.19*grain+.083*chip+.099*brush,0.,1.08)
    cel[:,:,:3]+=(-10.+14.*grain+6.3*brush+11.*dry+9.*chip)[:,:,None]
    cel[:,:,3]*=weight
    return np.rint(np.clip(cel,0,255)).astype('uint8')
