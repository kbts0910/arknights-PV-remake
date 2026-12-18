"""Peripheral illumination, viewfinder and small running captions."""
from board import *
def rule(camera):
    f=frames([1906,1912,1920,1938,1949,1965,1980,1991,2006,2010,
              2019,2025,2029,2034,2039,2045,2050,2055,2060,2065,2071,2075])
    # Underlying plates change beneath the fixed type. Retain the repeated
    # verticals and cancel the occasional white chip of a marble tile.
    def hold(area,start,end):
        x,y,w,h=area
        samples=[]
        for n,img in f.items():
            if not start<=n<=end:continue
            p=img[y:y+h,x:x+w,1].astype(np.float32)
            lo=shrink(p,3)
            a=unit((p-lo)/np.maximum(72.,248.-lo))
            samples.append(a)
        alpha=unit(np.percentile(samples,54,axis=0).astype(np.float32)*1.079)
        return encode([251,248,250],alpha*smooth((alpha-.025)/.124))
    mark=hold((886,161,145,53),1906,2015)
    camera.hold('verse_number',166,mark,1898,2015,886,161)
    for name,area in [('verse',(48,721,26,113)),('sign',(127,795,39,37)),
                      ('title_row',(41,858,282,26)),('title_second',(41,884,282,26))]:
        plate=hold(area,2016,2076)
        x,y=area[:2]
        camera.hold('footer_'+name,166,plate,2016,2076,x,y)
        camera.hold('upper_'+name,166,plate,2077,2146,x+1545,y-551)
    # Subpixel-sharp reticle on the optical axis. Its energy is stable
    # when the square field moves and the printed text is displaced.
    shape=(210,210)
    y,x=np.indices(shape,np.float32)
    y-=104.5
    x-=104.5
    a=smooth((1.07-np.minimum(abs(x),abs(y)))/.93)*smooth((95.-np.maximum(abs(x),abs(y)))/1.19)
    ring=smooth((1.16-abs(np.hypot(x,y)-19.9))/.93)
    camera.hold('viewfinder',139,encode([239.,239.,239.],np.maximum(a,ring)*.89),2016,2146,855,435)
def borders(cam):
    # The thin optical bleed beyond the gate is separate from the scenery.
    # Sample only time-varying illumination at the margin of the image.
    instants=[1898,1899,1900,1901,1902,1903,1904,1908,1914,1916,1918,1921,1922,1923,1924,1925,
              1930,1935,1938,1946,1954,1958,1961,1962,1966,1970,1976,1977,1985,1994,1995,
              2002,2010,2014,2015,2016,2017,2018,2019,2020,2025,2031,2039,2046,2054,
              2063,2070,2073,2075,2077,2084,2096,2102,2105,2111,2115,2118,2122,2130,2135,2139,2142,2144,2145,2146]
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
    cam=Board()
    rule(cam)
    cam.marked('caption')
    sky=Board()
    borders(sky)
    sky.marked('gate')
if __name__=='__main__':main()
