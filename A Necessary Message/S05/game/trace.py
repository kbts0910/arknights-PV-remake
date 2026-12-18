"""Sparse print and camera marks used in the full-frame reconstruction."""
from board import *
import csv
def white_mask(img):
    b,g,r=c.split(img)
    return (b>177)&(g>186)&(r>177)&(c.absdiff(b,r)<30)
def regions(active,pad=6):
    idx=np.where(active)[0]
    if not len(idx):return []
    clusters=np.split(idx,np.flatnonzero(np.diff(idx)>pad)+1)
    return [(int(v[0]),int(v[-1])+1) for v in clusters if len(v)>2]
def trace():
    target=BASE/'study'
    rows=[]
    bits=[]
    for n,im in grab(range(START,END+1),crop=False):
        mask=white_mask(im)
        areas=regions(mask.sum(1)>7)
        white=[]
        for a,b in areas:
            if b-a<5:continue
            xs=regions(mask[a:b].sum(0)>2,16)
            white.append(f'y{a}-{b}: '+','.join(str(u)+'-'+str(v) for u,v in xs if v-u>6)[:91])
        rows.append([n,int(mask.sum()),' | '.join(white)])
        if n%20==0:
            print(n,rows[-1][1],flush=True)
        if n in (1898,1901,1902,1903,1904,1907,1910,1915,1916,1918,1921,1922,
             1923,1924,1925,1935,1941,1960,1963,1977,1988,1995,2000,2008,2010,
             2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2023,2027,
             2032,2040,2050,2067,2069,2071,2072,2073,2074,2075,2077,2078,2079,
             2080,2081,2082,2083,2084,2085,2087,2091,2099,2103,2110,2117,2121,
             2123,2126,2130,2134,2136,2138,2140,2141,2142,2143,2144,2145,2146):
            band=c.resize(np.uint8(mask)*255,(512,288),interpolation=c.INTER_AREA)
            c.putText(band,str(n),(9,27),c.FONT_HERSHEY_SIMPLEX,.73,255,1,c.LINE_AA)
            bits.append(band)
    with (target/'print.csv').open('w',newline='') as dest:csv.writer(dest).writerows(rows)
    for i in range(0,len(bits),12):
        portion=bits[i:i+12]
        while len(portion)%3:portion.append(np.zeros_like(portion[0]))
        save(target/f'letters{i//12}.jpg',np.vstack([np.hstack(portion[k:k+3]) for k in range(0,len(portion),3)]))
if __name__=='__main__':trace()
