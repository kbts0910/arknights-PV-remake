"""Procedural cast acrylic. The clear skirt exposes neighbouring sleeves and type."""
import numpy as np
import cv2
from surface import A

def make():
    h,w=468,654
    y,x=np.mgrid[0:h,0:w].astype('float32')/3
    d=np.minimum(np.minimum(x,218-x),np.minimum(y,156-y))
    u=x/218
    v=y/156
    rng=np.random.default_rng(825)
    def noise(n,m):
        return cv2.resize(rng.normal(0,1,(m,n)).astype('float32'),(w,h),interpolation=2)
    def gauss(x0,y0,w,h):
        return np.exp(-.5*((u-x0)/w)**2-.5*((v-y0)/h)**2)
    def fade(k):
        a=np.clip(k,0,1)
        return a*a*(3-2*a)
    face=np.full((h,w,3),[207,201,187],'float32')
    def wash(w,c):
        face[:]+=(np.array(c)-face)*w[...,None]
    # Warm core. Overhead strips along the right shoulder, with a short
    # reflection of the studio under the bottom bevel.
    wash(gauss(.31,.35,.46,.37)*.63,[193,185,169])
    wash(gauss(.24,1.18,.48,.39)*.78,[253,244,227])
    wash(gauss(1.03,.06,.31,.6)*.90,[254,255,243])
    wash(gauss(.97,.37,.18,.63)*.56,[255,255,251])
    wash(gauss(.92,.32,.053,.72)*.34,[247,255,254])
    wash(gauss(.68,.07,.24,.23)*.55,[238,244,230])
    wash(gauss(.11,.17,.32,.06)*.21,[215,215,203])
    irregular=noise(24,18)*.52+noise(114,87)*.28+noise(645,396)*.15
    # Transparent border with small variations in the two bevels.
    rail=d+.44*irregular
    wash(np.exp(-rail/4.4)*.81,[255,255,252])
    for k,a in [(1.6,.46),(6.6,.2),(8.6,.16),(13.6,.09)]:
        wash(np.exp(-np.abs(rail-k)*1.27)*a,[255,254,250])
    for k,a in [(2.93,.29),(7.8,.122),(10,.085)]:
        wash(np.exp(-np.abs(rail-k)*1.25)*a,[115,102,92])
    wash(np.exp(-abs(y-1.3)/2.94)*.71,[135,127,113])
    wash(np.exp(-abs(y-2.95)*1.26)*.54,[111,106,93])
    wash(np.exp(-abs(x-6.4)*.29)*.18,[255,251,240])
    wash(np.exp(-abs(x-198)*.23)*.21,[255,255,255])
    # Low ridges and stamped press points. These are not letter shapes.
    for xc in [87,102,112]:
        radius=np.sqrt(((x-xc)/3.45)**2+((y-9.)/1.28)**2)
        wash(np.exp(-2.63*np.abs(radius-1))*.48,[239,239,234])
        wash(np.exp(-radius*1.22)*.48,[117,108,91])
    for xc in range(34,97,5):
        wash((np.exp(-((x-xc)/1.5)**2)*np.exp(-((y-147)/1.61)**2))*.36,[244,244,231])
    # Glancing highlights on the hinge which faces the area light.
    for n,v0 in [(2.8,.52),(5.4,.42),(8.3,.37)]:
        wash(np.exp(-abs(rail-n)*1.12)*v0,[255,255,255])
    wash(np.exp(-abs(y-151)*.42)*.48,[255,255,255])
    wash(fade((22-x+irregular)/6.4)*fade((y+irregular-9)/3.)*.45,[243,239,233])
    for x1,y1,width,height in [(194,139,18,5),(174,145,4,6),(181,145,4,6),(194,119,8,19),
                               (201,137,9,5),(17,138,7,13),(174,10,42,4),(207,128,5,15)]:
        wash(fade((width*.5-abs(x-x1)+irregular)*.94)*fade((height*.5-abs(y-y1)+irregular)*.99)*.74,[255,255,254])
    face+=(noise(73,50)*.74+noise(374,308)*.75+noise(9,6)*1.11+noise(w,h)*1.1)[:,:,None]
    alpha=np.minimum(.95, .4+.26*fade(rail/4)+.34*fade((rail-4)/20))
    alpha*=1.-.31*fade((15-x)/14)
    # Material remains transparent near the leading lip even from the side.
    alpha*=1.-.16*fade((y-144)/11)
    out=np.dstack((np.clip(face[:,:,::-1]+.5,0,255),alpha*255))
    assert cv2.imwrite(str(A/'laminate.png'),np.uint8(out),[16,6])

if __name__=='__main__':make()
