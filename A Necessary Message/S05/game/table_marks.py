from table_pins import *
# Source exposure, head centre, foot centre, widths of sphere and base,
# lower half-height of the foot on the projected board.
SHOTS={
0:(2020,51,56,67,99,25,34,19),
1:(2034,69,202,88,248,26,33,19),
2:(2025,42,256,60,298,26,34,19),
3:(2020,59,343,75,392,26,34,20),
4:(2031,99,482,114,529,27,36,21),
6:(2064,55,229,71,284,25,34,18),
8:(2040,546,240,554,289,25,34,20),
10:(2065,797,180,800,228,25,33,18),
11:(2020,1842,63,1820,104,25,35,21),
12:(2050,1448,410,1437,460,26,35,20),
13:(2050,1628,480,1612,530,27,36,21),
14:(2065,836,444,837,568,40,45,24),
15:(2065,835,617,835,655,53,44,22),
16:(2050,1322,519,1250,535,25,34,20),
17:(2035,471,668,483,717,28,37,23),
18:(2050,639,718,646,776,29,37,23),
19:(2016,442,612,447,664,26,36,22),
20:(2016,1109,720,1100,763,27,36,23),
21:(2016,1423,743,1412,782,27,36,23),
22:(2016,1772,752,1754,798,27,37,23)}
def pincheck():
    samples=frames(set(q[0] for q in SHOTS.values()))
    blocks=[]
    for k,(n,x1,y1,x2,y2,r1,r2,edge) in SHOTS.items():
        x=(x1+x2)//2
        y=(y1+y2)//2
        src=samples[n][132:948]
        part=c.getRectSubPix(src,(181,195),(float(x),float(y)))
        patch=u8(part.astype(np.float32)*1.17+16.)
        for j in (1,2):
            u,v,r=(x1,y1,r1) if j==1 else (x2,y2,r2)
            center=(90+u-x,97+v-y)
            c.ellipse(patch,center,(r,r if j==1 else edge),0.,0.,360.,(97,201,138),1,c.LINE_AA)
            c.drawMarker(patch,center,(81,208,176),c.MARKER_CROSS,7,1)
        c.putText(patch,str(k),(7,19),c.FONT_HERSHEY_SIMPLEX,.54,(154,200,167),1,c.LINE_AA)
        blocks.append(patch)
    save(WORK/'calipers.jpg',np.vstack([np.hstack(blocks[i:i+5]) for i in range(0,20,5)]))
if __name__=='__main__':pincheck()
