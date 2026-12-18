"""Limited-access personnel file. Editable vector profile with screened light."""
film_lens=6500
lens(d=film_lens);shutter(.33)
s['view_frame']=1972
tag(1818,'General Control');tag(1839,'Kristen Wright');tag(1884,'Limited access');tag(2340,'Push through')
section('01    Lighting')
plate('Radial light',-2,-2,1924,1084,tex('Information system / paper','surfaces/studioK.png'),-4)
section('02    Kristen Wright / silhouette')
m,t,out=shader('Amber half-tone','151411')
v=node(t,'TexCoord',-1930,0).outputs['Generated']
def multiply(q,v,x,y):return mathnode(t,'MULTIPLY',q,v,x,y)
xs=sep(t,v,0,-1740,480);ys=sep(t,v,1,-1740,-430)
vector=node(t,'VectorMath',-1540,100);vector.operation='MULTIPLY'
wire(t,v,vector.inputs[0]);vector.inputs[1].default_value=(1,1,0)
dist=node(t,'VectorMath',-1280,100);dist.operation='DISTANCE'
wire(t,vector.outputs[0],dist.inputs[0]);dist.inputs[1].default_value=(1.073,.75,0)
amp=mixlist(t,dist.outputs['Value'],[(0,'696358'),(.28,'544f44'),(.45,'3a3932'),(.60,'201f1c'),(.88,'10100d'),(1,'090707')],-960,240,'EASE')
def carrier(q,x,y):
 return mathnode(t,'SINE',multiply(q,2*pi*58,x,y),0,x+200,y)
sx=carrier(mathnode(t,'ADD',xs,ys,-1310,-340),-1080,-340)
sy=carrier(mathnode(t,'SUBTRACT',xs,ys,-1310,-680),-1080,-680)
screen=mathnode(t,'GREATER_THAN',mathnode(t,'ADD',sx,sy,-580,-560),.95,-370,-560)
fall=mixlist(t,dist.outputs['Value'],[(0,.11),(.43,.25),(.59,.42),(.82,.29),(1.,0.)],-645,-116)
led=mix(t,multiply(screen,fall,-138,-425),amp,col('050302'),89,0)
# A wide vertical lamp grazes the back of the silhouette as the lens
# crosses the plane. The amber field stays fixed relative to the gate.
window=node(t,'TexCoord',-1638,1071).outputs['Window']
wx=sep(t,window,0,-1468,1102)
wy=sep(t,window,1,-1469,836)
flare=mixlist(t,wx,[(0,'110f0c'),(.205,'141411'),(.37,'1a1916'),(.51,'201f1b'),
 (.676,'2a2723'),(.76,'302e28'),(.782,'3a3730'),(.836,'777454'),(.897,'85825b'),(1,'89865a')],-1090,1163,'EASE')
cross=mixlist(t,wy,[(0,.674),(.49,1),(.988,1.37)],-1114,849)
flare0=node(t,'VectorMath',-667,1055);flare0.operation='SCALE'
wire(t,flare,flare0.inputs[0]);wire(t,cross,flare0.inputs[3])
flash=variable(t,[(1818,0),(2350,0),(2353,.065),(2354,.14),(2356,.331),(2357,.548),(2358,.963),(2359,.796)],'Flare',-179,440)
reflected=mix(t,multiply(screen,.044,-365,887),flare0.outputs[0],col('0b0b09'),-62,997)
wire(t,mix(t,flash,led,reflected,330,209),out)
o=fill('Wright / restricted',read('film/kristen.json'),m,0)
arrival=[-1268,-1072,-854,-675,-522,-410,-325,-259,-203,-158,-121,-90,-64,-47,-34,-23,-15,-8,-4,-2,0]
for i,dx in enumerate(arrival):
 f=i+1818;shift(o,f,1000+dx,540)
 scale=lerp(.984,1,i/20);size(o,f,scale)
 key(r,'motion_blur_shutter',f,sample(i,[(0,.365),(6,.48),(12,.31),(18,.24)]))
# The push is centred on the optical axis, not on the centroid of the
# coat. Its reference point is 40 pixels to the right of that axis.
kpose=[(1840,1.),(1852,1.002),(1888,1.021),(1933,1.039),(1982,1.052),
       (2008,1.057),(2085,1.0679),(2175,1.075),(2242,1.078),(2299,1.079),
       (2336,1.079),(2338,1.080),(2339,1.082),(2340,1.086),(2341,1.092),
       (2342,1.1),(2343,1.109),(2344,1.123),(2345,1.14),(2346,1.161),
       (2347,1.185),(2348,1.215),(2349,1.252),(2350,1.299),(2351,1.357),
       (2352,1.433),(2353,1.534),(2354,1.667),(2355,1.868),(2356,2.157),
       (2357,2.775),(2358,4.165),(2359,6.98)]
for f,mag in kpose:
 shift(o,f,960+40.35*mag,540+.37*mag)
 size(o,f,mag,mag,1)
for f,k in [(1838,.335),(1847,.394),(1857,.19),(1883,.45),(1910,.25),(2338,.24),(2342,.47),(2346,.608),(2350,.644),(2353,.496),(2355,.334),(2357,.254),(2358,.343),(2359,.572)]:key(r,'motion_blur_shutter',f,k)
section('03    Nameplate')
title=group('Co-founder',0,0,42)
plate('Rhine Lab negative',0,0,112,78,black,0,title)
logo('Founders mark',56,32,99,'f5f5ef',1,title)
text('RHINE·LAB',14,63,84,4.7,'fcfcfc',2,title,'DemiBold',tracking=6.4)
text('CO-FOUNDER/CONTROL',124,3,272,16.7,'171a18',1,title,'DemiBold')
text('KRISTEN WRIGHT',124,30,412,36.2,'0b100d',1,title,'Bold')
plate('Credentials line',0,76,1030,2.68,black,.9,title)
text('PHD',124,90,38,12,'121513',1,title,'Bold')
text('IN PARTICLE PHYSICS',168,90,179,12,'25251e',1,title,'DemiBold')
for f,x,y,w in [(1837,1908,648,1),(1838,1757,648,1),(1839,1667,648,1),(1840,1583,648,1),(1841,1522,648,1),(1842,1476,648,1),(1844,1411,649,1),(1846,1366,650,1),(1848,1336,650,1),(1850,1313,650,1),(1853,1293,650,1),(1856,1283,651,1),(1859,1280,651,1),(1890,1286,652,1.006),(1960,1296,654,1.028),(2050,1302,657,1.041),(2150,1307,659,1.055),(2338,1309,660,1.067),(2340,1313,661,1.073),(2344,1328,666,1.115),(2347,1353,675,1.187),(2350,1401,692,1.337),(2352,1461,713,1.54),(2353,1510,731,1.71),(2354,1582,755,1.942),(2355,1696,795,2.285),(2356,1898,865,2.866),(2357,2271,997,3.93)]:
 shift(title,f,x,y+3.25);size(title,f,w if f>=2336 else w*sample(f,[(1837,.974),(1859,.968),(1900,.981),(1980,.989),(2060,.996),(2200,1)]))
visibility(title,(1838,2357))
run('film/spine.py')
section('04    Scan signal')
ticker=screen_layer('Scan signal',14)
def seek(name,offset,arrival,kind='disc'):
    part=group(name,p=ticker)
    if kind=='ring':orbit('Seek',0,0,5.28,'e79d2d',1.72,1,part,n=48)
    elif kind=='bar':tile('Signal',0,0,22,2.1,'e49b23',1,part)
    else:disc('Signal',0,0,3.79,'e49b23',1,part,segments=24)
    for j,x0 in enumerate(arrival[1:]):
        f=arrival[0]+2*j
        shift(part,f,x0,sample(f,[(1860,253),(1870,251),(1880,249),(1896,245)]))
    for f,x,y,k in [(1896,1640,245,.954),(1910,1646,242,.955),(1945,1659,237,.968),
            (1990,1671,231,.973),(2080,1685,225,.987),(2180,1695,221,.995),
            (2329,1699,220,1),(2337,1699,220,1),(2340,1707,216,1.011),
            (2343,1734,205,1.044),(2346,1791,180,1.137),(2348,1861,150,1.243),
            (2350,1973,97,1.45),(2354,2378,-10,1.88)]:
        shift(part,f,x+offset*k,y)
        size(part,f,k)
    visibility(part,(arrival[0],2350))
seek('Horizon',40,[1860,1810,1751,1719,1697,1685,1678,1671,1669,1668,1669,1670,1670,1669,1671,1673,1674,1676,1677],'bar')
seek('A',0,[1863,1816,1742,1692,1667,1652,1644,1638,1634,1632,1632,1633,1635,1637,1638,1639,1640])
seek('B',29,[1869,1811,1747,1713,1691,1678,1671,1665,1662,1662,1663,1665,1666,1666,1667])
seek('Target',60,[1872,1834,1776,1742,1722,1709,1701,1695,1692,1692,1692,1693,1694],'ring')
seek('C',90,[1878,1806,1772,1751,1739,1729,1725,1723,1722,1723])
seek('D',121,[1882,1836,1804,1782,1769,1760,1755,1753])
