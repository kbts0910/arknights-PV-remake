"""Orbit camera notes. Contour guides drawn on local 50% studies.
The outer areas are shown only in the survey and omitted from the props.
"""
from paintbox import *
from table_study import paint
PIVOTS=[1898,1900,1902,1904,1907,1911,1916,1921,1927,1934,1941,1947,1952,1956,1959,1961]
RUBBLE=[1962,1964,1967,1971,1976]
KNIGHT=[1977,1980,1986,1991,1994]
CRASH=[1995,1996,1998,2001,2006,2010,2013,2015]
SEQUENCE=[PIVOTS,RUBBLE,KNIGHT,CRASH]
ORB=MATS/'orbit'
ORB.mkdir(exist_ok=True,parents=True)
GUIDES=WORK/'orbit'
GUIDES.mkdir(exist_ok=True)
def survey(views):
    for n,img,miss in guide_frames(views):
        clean=fill(img,miss)
        g=clean.copy()
        g=u8(g.astype(np.float32)*1.32+7.)
        grid=c.resize(g,(960,408),interpolation=c.INTER_AREA)
        for u in range(0,960,50):
            for v in range(0,408,50):
                c.drawMarker(grid,(u,v),(128,166,171),c.MARKER_CROSS,7,1)
                if u%200==0:c.putText(grid,str(v),(u+3,v+12),c.FONT_HERSHEY_SIMPLEX,.34,(147,208,229),1,c.LINE_AA)
                if v%200==0:c.putText(grid,str(u),(u-10,v+21),c.FONT_HERSHEY_SIMPLEX,.34,(212,174,153),1,c.LINE_AA)
        c.putText(grid,str(n),(218,48),c.FONT_HERSHEY_SIMPLEX,.59,(97,196,222),1,c.LINE_AA)
        save(GUIDES/f'path_{n}.jpg',grid)
        save(GUIDES/f'clear_{n}.jpg',g)
        save(GUIDES/f'reserve_{n}.png',u8(255.*miss))
        print('guide',n,flush=True)
if __name__=='__main__':survey([n for seq in SEQUENCE for n in seq])
