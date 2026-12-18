"""Hand-entered survey boundaries. The roughness is procedural, not a map scan.
The height field and the dye layer share a coordinate system on a 530-unit
square plate. The high features move relative to the coastline as it turns.
"""
from surface import A,save
import cv2 as cv
import numpy as np

SHORE=[
 (-245,-42),(-218,-136),(-201,-154),(-157,-125),(-147,-152),
 (-72,-212),(-50,-203),(-78,-148),(-57,-95),(-68,-42),
 (-23,-3),(16,-21),(37,-12),(58,-34),(46,-118),(25,-146),
 (85,-184),(135,-192),(149,-216),(208,-194),(173,-158),
 (166,-126),(200,-85),(178,-9),(164,43),(208,132),(186,152),
 (156,159),(97,169),(26,219),(-66,215),(-87,198),(-144,126),
 (-179,88),(-205,87),(-225,39)]
RIDGE=[
 (-196,-70),(-174,-93),(-130,-74),(-85,-32),(-72,-8),
 (-55,25),(-33,40),(9,46),(42,44),(70,22),(93,19),(117,45),
 (111,72),(137,117),(103,103),(82,120),(65,76),(45,56),
 (6,58),(-31,64),(-50,103),(-65,95),(-83,68),(-122,38),
 (-167,19),(-182,-5)]
def build():
    n=1024
    y,x=np.mgrid[:n,:n].astype('float32')
    x=(x+.5)*530/n-265;y=(y+.5)*530/n-265
    rng=np.random.default_rng(78)
    def noise(count):
        return cv.resize(rng.standard_normal((count,count),dtype='float32'),(n,n),interpolation=2)
    def brush():
        return noise(18)*2.91+noise(25)*2.2+noise(49)*1.41+noise(92)*.84+noise(186)*.612
    dx,dy=brush(),brush()
    def outline(points,rough,margin,sigma):
        b=np.zeros((n,n),'uint8')
        cv.fillPoly(b,[np.int32((np.array(points)+265)*n/530)],255)
        distance=(cv.distanceTransform(b,cv.DIST_L2,5)-cv.distanceTransform(255-b,cv.DIST_L2,5))*530/n
        a=cv.remap(distance,(x+dx*rough+265)*n/530,(y+dy*rough+265)*n/530,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        return np.clip(.5+(a+margin)/sigma,0,1)
    foot=outline(SHORE,1.28,0,28)
    light=outline(RIDGE,.925,41,83)
    high=outline(RIDGE,.736,4,27)
    t=cv.GaussianBlur(high*.674+light*.318,(0,0),7)
    # The east arm is visibly higher. The centre is a low saddle.
    def peak(a,b,sx,sy):
        return np.exp(-.5*((x-a)**2/(sx*sx)+(y-b)**2/(sy*sy)))
    body=np.clip(peak(-112,-17,129,97)+peak(97,72,94,109),0,1)
    elev=np.clip(t*(.596+.303*peak(106,72,104,103)+.196*peak(-114,-23,82,63))+.14*body,0,1)
    ev=elev*foot
    save('height',np.clip(255*ev,0,255))
    # Crossed screens in the lighter edge of the suspended powder.
    screen=np.maximum(np.cos((x+y*.927)*.97)**7,np.cos((x-y*.882)*.998)**5)
    stipple=rng.standard_normal((n,n),dtype='float32')
    m1=(np.clip(body*.37+.384*light,0,1))[:,:,None];m2=high[:,:,None]
    dye=(1-m1)*np.array([192,125,72])+m1*np.array([158,104,66])
    dye=dye*(1-m2)+m2*np.array([112,92,72])
    dye+=(noise(74)*2.21+stipple*5.6+screen*5.6)[:,:,None]
    cov=foot*np.clip(.498+.249*body+.204*light+.281*high+screen*.167+stipple*.074,.08,1)
    a=np.dstack([dye[...,::-1],cov*255]);cv.imwrite(str(A/'sami.png'),np.uint8(np.clip(a,0,255)),[16,6])
if __name__=='__main__':build()
