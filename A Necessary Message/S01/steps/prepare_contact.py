"""Rebuild isolated boot instep and toe paintings. Never write whole source frames."""
from prepare import cv, np, root, mask

def build():
    v=cv.VideoCapture(str(root.parents[1]/"A Necessary Message.mp4"))
    v.set(cv.CAP_PROP_POS_FRAMES,362)
    # frame, asset, horizontal crop, height
    keys={362:('settle',65,626,378),365:('release',0,455,241),
          368:('pivot',962,1664,560),381:('heelback',505,850,346),
          384:('retreat',122,647,224),390:('high',824,1540,560)}
    for n in range(362,391):
        ok,frame=v.read()
        if n not in keys: continue
        name,l,r,h=keys[n]
        region=frame[256:256+h,l:r]
        lum=cv.cvtColor(region,cv.COLOR_BGR2GRAY).astype('f')
        ink=np.maximum(mask((222-lum)/39),cv.GaussianBlur(mask((222-lum)/39),(0,0),8)*.84)
        y,x=np.mgrid[:h,:r-l]
        edge=mask(np.minimum(r-l-1-x, x if l else 100)/65)
        if h<560:edge*=mask((h-1-y)/38)
        if name=='heelback':
            edge=mask((x+l-np.interp(y,[0,75,181,270,358],[670,611,530,538,580])+15)/14)
        if name=='settle':ink*=mask((x-50)/20)
        col=(region.astype('f')-[225,223,222])/np.maximum(.26,ink[...,None])+[225,223,222]
        if name=='settle':col=(col-222)*1.06+222
        rgba=np.dstack([np.clip(col,0,255).astype('uint8'),np.round(ink*edge*255).astype('uint8')])
        cv.imwrite(str(root/(name+'.png')),rgba)
    v.release()
if __name__=='__main__':build()
