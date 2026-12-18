"""Letterpress animation. Each appearance is an isolated neutral ink
exposure; the mask is registered to its word and cannot carry the floor,
chess pieces or a sky plate. The lettering is independent of the
secondary scrollwork, rim light and captions.
"""
from board import *
from collections import defaultdict

def impression(img,small=False,pulse=False):
    blue,green,red=c.split(img.astype(np.float32))
    low=np.minimum(blue,np.minimum(green,red))
    high=np.maximum(blue,np.maximum(green,red))
    # Warm highlights on ivory objects and blue-grey reflected light are
    # distinct from the nearly neutral display type in this scene.
    colour=high-low
    if small:
        solid=smooth((low-131.)/94.)*smooth((51.-colour)/32.)
        valid=spread((solid>.22).astype(np.uint8),4)
        base=shrink(low,2)
        matte=unit((low-base-9.)/np.maximum(54.,240.-base))
        return unit(np.maximum(solid,matte*valid*smooth((50.-colour)/33.)))
    core=smooth((low-192.)/47.)*smooth((36.-colour)/21.)
    core*=smooth((green-193.)/38.)
    support=spread((core>.339).astype(np.uint8),13 if not pulse else 7)
    if not pulse:
        # Break off the stray pinprick of white on the polished chessmen.
        sample=spread((core>.65).astype(np.uint8),3)
        _,regions,stats,_=c.connectedComponentsWithStats(sample,connectivity=8)
        large=stats[:,c.CC_STAT_AREA]>226
        large[0]=False
        support*=spread(np.uint8(large[regions]),15)
    density=blur(low,1.75)
    # A local baseline gives the correct grey level where a white stroke
    # is deliberately sent out of focus over the passing chessboard.
    base=shrink(density,14)
    num=np.maximum(low-base-3.,0.)
    chalk=unit(num/np.maximum(56.,244.-base))
    neutral=smooth((58.-colour)/31.)
    edge=chalk*neutral*smooth((low-49.)/82.)*support
    edge*=smooth((density-43.)/77.)
    weight=.95 if pulse else 1.
    return unit(np.maximum(core,edge*weight))

class Press:
    def __init__(self):
        self.deck=Board()
        self.total=defaultdict(int)
    def line(self,name,z,n,alpha,x=0,y=132):
        if not alpha.size:return
        u,v,w,h=c.boundingRect((alpha>.016).astype(np.uint8))
        if not w or not h:return
        a=unit(alpha[v:v+h,u:u+w])
        ink=encode([251.,249.,250.],a)
        self.deck.unique(name,z,n,ink,x+u,y+v,trim=False)
        self.total[name]+=1
    def fine(self,n,frame,name,bounds,z=163):
        x0,y0,x1,y1=bounds
        b=frame[y0:y1,x0:x1]
        a=impression(b,True)
        return self.line(name,z,n,a,x0,y0)
    def first(self,n,frame):
        if n<=1900:return
        if n<=1903:
            im=frame[132:742]
            a=impression(im,pulse=True)
            y,x=np.indices(a.shape,np.float32)
            a*=((y<391.)|((x>636.)&(x<1346.)))
            self.line('kings_open',159,n,a)
            return
        # Three typeset bands descend by separate amounts. The long tail
        # of the N crosses the parenthesis; it is retained on the upper band.
        pulse=(n<=1906 or 1914<=n<=1919 or 1922<=n<=1927 or 1935<=n<=1938 or n>=2012)
        x0=0 if n in (1922,1923,1924) or n>=2014 else (234 if n<=1934 else 281)
        x1=1920 if n in (1922,1923,1924) else (1678 if n<=1934 else 1637)
        y0=136 if n<=1918 else 232
        y1=(632 if n<1922 else 948 if n<1938 else 792)
        a=impression(frame[y0:y1,x0:x1],pulse=pulse)
        y,x=np.indices(a.shape,np.float32)
        y+=y0
        x+=x0
        # Do not attach chrome rim or microtype to the leading K.
        if n<1922:
            gate=(x>343.)&(x<1578.)
            a*=gate
            if n<1914:a*=y<621.
            small=(x>722.)&(x<1201.)&(y>426.)
            if n>=1914:
                small=(x>782.)&(x<1145.)&(y>449.)
                if n==1916:small&=(y>454.)
        else:
            gate=((x>390.)&(x<1583.))|(y>466.)
            if n>=2014:gate|=(x>53.)&(y>297.)
            a*=gate
            small=(x>786.)&(x<1128.)&(y>467.)&(y<576.)
        top=nmap(n,{1904:266,1913:275,1914:279,1915:297,1916:319,1917:344,1918:367,1919:383,1921:398,1925:408,1940:412,1965:416,1995:417,2015:412})
        spine=top+53.+(x-963.)*.84
        wing=(x>955.)&(x<1087.)&(np.abs(y-spine)<8.)
        wing|=(x>840.)&(x<958.)&(np.abs(y-top-64.+(x-965.)*.29)<6.)
        if n>=1915:small&=~wing
        if n<1909:small&=False
        # The lower row enters as a blast that momentarily covers the
        # entire width before it follows its own settling curve.
        if n<1922:queen=np.zeros_like(small)
        elif n<=1924:queen=y>471.
        else:
            bar=nmap(n,{1925:615,1930:610,1933:606,1935:584,1936:568,1937:555,1939:545,1943:540,1960:539,2004:541,2014:529})
            queen=(y>bar)&~small
            queen|=((x<720.)|(x>1153.))&(y>bar-28.)&(y>528.)
        small&=~queen
        if n<1914:a*=((y<424.)|small)
        a*=(x>298.)|(y>519.)
        if n>=1919 and n<2014:a*=(x>279.)|(y>460.)
        first=a*(~queen&~small)
        if n<=1918:first*=y<556.
        if 1919<=n<1922:first*=y<581.
        self.line('kings',157,n,first,x0,y0)
        if n>=1909:self.line('bridge',156,n,a*small,x0,y0)
        if n>=1922:self.line('queens',158,n,a*queen,x0,y0)
        if n>=1967:
            for tag,start,u,v in [('beat',1967,301,574),('the',1973,779,1134),('drums',1983,1312,1640)]:
                if n<start:continue
                if n>=2011:u-=190
                self.fine(n,frame,tag,(u,785,v,856))
    def overhead(self,n,frame):
        # The W scrolls under its small preposition then accelerates
        # left, leaving a row of dry droplets.
        y0,y1=132,572 if n<=2018 else 376
        a=impression(frame[y0:y1],pulse=n<=2021 or n>=2070)
        y,x=np.indices(a.shape,np.float32)
        y+=y0
        if n<=2018:
            self.line('worlds_open',159,n,a,0,y0)
        else:
            centre=nmap(n,{2019:225.,2022:209.,2028:196.,2042:190.,2064:186.,2070:180.,2075:134.})
            narrow=(np.abs(x-centre)<49.)&(y>185.)&(y<271.)
            edge=nmap(n,{2019:286.,2023:293.,2033:274.,2044:251.,2060:241.,2067:222.,2072:174.,2074:94.,2075:15.})
            end=nmap(n,{2019:1885.,2022:1676.,2028:1590.,2035:1557.,2044:1540.,2064:1532.,2071:1515.,2076:1465.})
            if n>=2069:narrow&=x<(edge+5.)
            corner=(x>end)&(x<1758.)&(y>189.)&(y<277.)
            if n<2037:corner&=False
            self.line('with',161,n,a*narrow,0,y0)
            if n>=2037:self.line('to_rule',161,n,a*corner,0,y0)
            body=(x>edge-12.)&(x<end+5.)&(y<351.)
            body&=~(narrow|corner)
            self.line('worlds',160,n,a*body,0,y0)
        if n>=2049:
            edge=round(nmap(n,{2049:1770,2059:1721,2066:1691,2070:1639,2072:1560,2073:1490,2074:1375,2075:1160}))
            self.fine(n,frame,'and_right',(edge,521,1920,591))
    def ruins(self,n,frame):
        # Directional smear travels through both words at the end of the shot.
        center=nmap(n,FLIGHT)
        y0=max(132,round(center-181.))
        y1=min(948,round(center+338.))
        x1=1640 if n>=2103 else 1669 if n>=2101 else 1764 if n>=2087 else 1920
        a=impression(frame[y0:y1,:x1],pulse=(n<=2081 or 2085<=n<=2088 or 2102<=n<=2106 or n>=2136))
        y,x=np.indices(a.shape,np.float32)
        y+=y0
        if n<=2083:
            if n==2077:a*=x>412.
            elif n<=2079:a*=(x>122.)&(x<1286.)
            else:a*=x<867.
            a*=y<771.
            self.line('king',158,n,a,0,y0)
        else:
            # A stepped boundary protects the descending tip of the N.
            cross=nmap(n,{2084:908,2085:852,2087:819,2090:771,2094:704,2099:677,2105:654,2120:625,2133:621,2146:571})
            a*=~((x>1579.)&(y<369.))
            leading=((y<center+64.)|(x<cross))&(x<886.)
            if n>=2140:
                leading=((y<center+53.)|(x<cross))&(x<783.)
            self.line('king',158,n,a*leading,0,y0)
            self.line('doms',157,n,a*(~leading),0,y0)
        if n>=2103:
            # A repeating narrow line of type on the right.
            box0=frame[132:948,1631:1746]
            printed=impression(box0,small=True)
            clear=printed[179:221]
            if clear.mean()<.189:
                printed[179:197]=0.
                printed[204:221]=0.
            self.line('won_repeat',162,n,printed,1631,132)
        if n>=2109:
            self.fine(n,frame,'right_mark',(1770,361,1920,695))
    def build(self):
        for n,f in grab(range(START,END+1),crop=False):
            if n in HOLDS:continue
            if n<2016:self.first(n,f)
            elif n<2077:self.overhead(n,f)
            else:self.ruins(n,f)
            if n%20==0:print('printed',n,flush=True)
        self.deck.marked('letterpress')
        print(dict(self.total),flush=True)
FLIGHT={2077:616.,2080:624.,2086:624.,2095:614.,2099:602.,2101:596.,2102:582.,2103:564.,
        2104:550.,2106:539.,2109:529.,2115:514.,2120:505.,2126:495.,2131:481.,
        2133:470.,2135:458.,2137:445.,2139:427.,2140:413.,2141:399.,2142:380.,
        2143:355.,2144:325.,2145:287.,2146:244.}
if __name__=='__main__':Press().build()
