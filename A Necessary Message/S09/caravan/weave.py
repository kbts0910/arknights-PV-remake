"""Paint individual wide working surfaces, before any character is cut.
Register selected exposures to remove lyrics, white ornaments and flutter.
The result is a materials library, never read by the playback renderer.
"""
from rail import *
GATHER=[
 [3400,3401,3402,3403,3404,3406,3408,3410,3413,3417,3421,3425,3428,3430,3432,3433,3434,3435],
 [3436,3437,3438,3440,3442,3444,3446,3449,3451,3452,3453,3458,3462,3466,3471,3476,3479,3480,3481,3482,3483,3484],
 [3485,3486,3487,3488,3489,3490,3491,3493,3494,3495,3496,3497,3498,3499,3500,3501],
 [3505,3506,3507,3508,3509,3510,3511,3512,3513,3514,3515,3517,3518],
 [3523,3524,3525,3526,3527,3528,3529,3530,3531,3532,3533,3534,3535,3537,3539,3540,3542,3543,3544,3545,3546,3547,3548]]
def factor(i,n):
    if i==2:
        return nmap(n,{3485:.01,3487:.035,3489:.15,3491:.62,3495:1.0,3498:1.,3501:.24})
    if i==3:
        return nmap(n,{3505:.12,3508:.5,3513:1.,3515:1.,3518:.48})
    if i==4:
        return nmap(n,{3523:.09,3525:.008,3526:.005,3529:.4,3531:1.,3536:1.,3542:.16,3546:.04,3547:.007,3548:6.})
    return 1.
def weak(n):
    return 3454<=n<=3479
def clouds_erase(n,src):
    out=blank()
    out[290:452,1240:1554]=255
    B,G,R=c.split(src[:,788:1800])
    y=np.arange(816,dtype=P)[:,None]
    central=nmap(n,{3400:277,3401:290,3404:333,3417:401,3427:418,3435:458})
    region=np.abs((y-central+222.)%444.-222.)<139.
    dark=((G<45)&(B<49)&(R<42)).astype(np.uint8)
    strips=spread(dark,2)
    marks=(region & (strips>0) & (spread(G,8)>67))
    out[:,788:1800][marks]=255
    return out
def caption_erase(i,n,src):
    out=blank()
    for side in ('l','r'):
        pic=read(ART/f'lace_{side}_{n}.png')
        if pic is None:continue
        obj=STAMP[n][side]
        x,y=[int(round(v)) for v in obj['keys'][0][1:3]]
        y+=124
        mask=(pic[:,:,3]>6).astype(np.uint8)*255
        out[y:y+pic.shape[0],x:x+pic.shape[1]]=spread(mask,4 if i==1 else 3)
    if i==1:
        out[369:440,:439]=255
        out[369:440,1481:]=255
        if weak(n):
            B,G,R=[P(a) for a in c.split(src)]
            red=((R-G>34.)&(R>97)).astype(np.uint8)
            hot=spread(red,8)
            out[222:558][hot[222:558]>0]=255
    elif i>1:
        out[646:770,1060:1510]=255
    return out
def setup():
    global STAMP
    STAMP={n:{} for n in range(3436,3549)}
    for row in initial(BASE/'lace.json'):
        name=row['name']
        if name.startswith('lace_'):
            _,side,key=name.split('_')
            STAMP[int(key)][side]=row
def samples(i):
    data=[]
    for n,f in grab(GATHER[i],crop=False):
        src=f[132:948].copy()
        skip=clouds_erase(n,src) if i==0 else caption_erase(i,n,src)
        skip[:3]=255
        skip[-3:]=255
        if i:
            skip[:,:2]=255
            skip[:,-2:]=255
        data.append((n,src,255-skip))
    return data
def exposure(i,offset,height,stack):
    w=SIZES[i][0]
    imgs=[]
    bands=[]
    for n,a,q in stack:
        pic=capture(i,n,a,offset,height,c.INTER_CUBIC)
        known=capture(i,n,q,offset,height)>249
        imgs.append(pic)
        bands.append(np.uint8(known))
    allpics=np.asarray(imgs)
    coverage=np.asarray(bands)
    count=coverage.sum(0,dtype=np.int16)
    mid=P(allpics[:,:,:,1])
    mid[coverage==0]=321.
    mid.sort(0)
    if i==0:
        r=unit((np.arange(w,dtype=P)[None,:]-757.)/77.)*unit((1800.-np.arange(w,dtype=P)[None,:])/77.)
        pct=.48+.29*r
    else:pct=.42 if i==1 else .46
    p=P(np.maximum(count-1,0))*pct
    idx=np.int32(p)
    low=np.take_along_axis(mid,idx[None],0)[0]
    high=np.take_along_axis(mid,np.minimum(len(stack)-1,idx+1)[None],0)[0]
    comp=low+(np.minimum(high,low+32.)-low)*(p-idx)
    num=np.zeros((height,w,3),np.float32)
    den=np.zeros((height,w),np.float32)
    for (n,_,_),q,img in zip(stack,coverage,allpics):
        v=(P(img[:,:,1])-comp)
        dev=(6. if i==0 else 9. if i==1 else 18.)
        weight=q*(factor(i,n)/(1.+(v/dev)**2))
        num+=img*weight[:,:,None]
        den+=weight
    return u8(num/np.maximum(.0000005,den[:,:,None])),u8(count)
def gather(i):
    stack=samples(i)
    w,h=SIZES[i]
    block=80
    scan=[exposure(i,top,min(block,h-top),stack) for top in range(0,h,block)]
    plate,count=[np.vstack(view) for view in zip(*scan)]
    print(SEQUENCE[i],len(stack),'isolated',int((count==1).sum()),'missing',int((count==0).sum()),flush=True)
    save(texture(i,'registered'),plate)
    save(texture(i,'count'),count)
def collect(groups):
    setup()
    for i in groups:gather(i)
if __name__=='__main__':collect(list(map(int,sys.argv[1:])) or range(5))
