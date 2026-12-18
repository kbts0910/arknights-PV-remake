"""Stencils for the longer tracked words. The moving focus is
retained pointwise in words.py. Each stencil prevents a shoulder
highlight merging with an S or the cheek light moving with an E.
"""
from letterpath import *
def path_rows():
    with TABLE.open('r',encoding='ascii') as data:
        it=csv.reader(data)
        next(it)
        return {(row[0],int(row[1])):float(row[2]) for row in it}
@lru_cache(maxsize=1)
def all_paths():return path_rows()
def slide(k,n):
    return all_paths()[k,surface_at(n)]
def pan(pic,x):
    return c.warpAffine(pic,mat(x)[:2],pic.shape[::-1],flags=c.INTER_LINEAR)
def file(k):return MATS/f'block_{k}.png'
def robust(samples):
    # Average in blocks to bound memory.
    pic=np.empty_like(samples[0])
    for y in range(0,pic.shape[0],64):
        block=np.stack([sample[y:y+64] for sample in samples])
        pic[y:y+64]=np.median(block,axis=0)
    return pic
def cut(m,x0,y0,x1,y1):
    out=np.zeros_like(m)
    out[y0:y1,x0:x1]=m[y0:y1,x0:x1]
    return out
def clean(m,scale=1.8,area=230):
    blurred=blur(m,scale)
    count,lab,stats,_=c.connectedComponentsWithStats(np.uint8(blurred>.23))
    keep=P([j>0 and row[-1]>area for j,row in enumerate(stats)])
    m=m*blur(spread(keep[lab],3),1.85)
    return unit((m-.019)/.968)
def make(key,ids,yrange):
    low,high=yrange
    rows=[]
    for n in ids:
        h=stock(n)[low:high]
        if key=='A':
            h=cut(h,1583,0,1750,high-low)
        else:
            h=pan(h,-slide(key,n))
            if key=='K':
                h=cut(h,251,0,1603,high-low)
                h[166:,1580:]=0.
            if key=='Q':
                h=cut(h,160,0,1808,high-low)
                h[:836-low,558:1470]=0.
            if key=='W':
                h=cut(h,277,0,1642,high-low)
        rows.append(u8(255.*h))
    g=P(robust(rows))/255.
    if key=='A':g=clean(g,1.12,15)
    else:g=clean(g,2.2,317)
    g=unit(g+.14*(g-blur(g,1.3)))
    field=np.zeros((1080,1920),np.float32)
    field[low:high]=g
    save(file(key),u8(255.*field))
    print(key,'impression',round(float(field.sum()),2),flush=True)
def produce():
    make('K',[4186,4188,4191,4195,4198,4201,4204,4206,4209,4211,4213,4216,4218,4221,4223],(0,301))
    make('A',[4211,4213,4214,4217,4219,4220,4222,4223,4225,4226],(142,254))
    make('Q',[4171,4176,4180,4184,4188,4191,4195,4199,4203,4207,4209,4211,4213,4217,4218,4222,4223,4225],(775,1080))
    make('W',[4255,4258,4260,4262,4264,4267,4271,4274,4276,4278],(380,647))
@lru_cache(maxsize=4)
def form(key):return P(read(file(key)))/255.
def moved(key,n):
    if key=='A':return form(key).copy()
    return pan(form(key),slide(key,n))
if __name__=='__main__':produce()
