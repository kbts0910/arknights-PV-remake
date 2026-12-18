"""Extend the unobstructed part of the world drawing onto the sleeve
and road. Only rectangular/polygonal samples outside the ornaments,
lettering and black wipes are projected onto this working surface.
"""
from landscape import *
from outer import DONORS
STRIPS={
 4328:[(4,4,721,1074)],4331:[(4,4,681,1075)],
 4338:[(471,4,759,934),(1416,3,1917,1074)],
 4357:[(490,4,752,945),(1424,4,1917,1076)],
 4369:[(475,4,717,953),(1411,4,1914,1076)],
 4379:[(558,4,1292,1075)],4388:[(544,4,1280,1075)],
 4404:[(534,4,1270,1075)],4410:[(514,4,1250,1076)],
 4427:[(5,553,238,1075),(618,547,1282,1076)],
 4430:[(5,545,241,1071),(607,554,1297,1071)],
 4445:[(5,603,239,1072)],4455:[(4,572,242,1072)],
 4462:[(4,579,233,1071)],4478:[(3,612,215,1066)],
 4492:[(4,735,239,1071)],4505:[(5,735,245,1071)],
 4510:[(5,768,203,1074)],4515:[(6,736,220,1074)],
 4517:[(4,731,220,1074)],4519:[(3,717,234,1073)]}
WIDE=[4282,4304,4309,4315,4320,4323,4325,4326,4327]
def aperture(n,frame):
    permit=np.zeros((1080,1920),np.uint8)
    if n in STRIPS:
        for x0,y0,x1,y1 in STRIPS[n]:permit[y0:y1,x0:x1]=255
    elif n in WIDE:
        gate=frame.min(2)
        white=gate>129
        permit[660:-5,4:631]=255
        permit[:,627:]=0
        if n==4282:permit[:823,250:]=0
        else:
            permit[794:,147:209]=0
            permit[805:860,215:362]=0
            permit[891:947,218:289]=0
            if n==4327:permit[:,540:]=0
        present=(spread(np.uint8(white),6)>0)
        permit[present]=0
        if n==4282:permit[738:990,125:209]=0
    return permit
def collect():
    w,h=SIZE
    colour=np.zeros((h,w,3),np.float32)
    weight=np.zeros((h,w),np.float32)
    donors=load_table(TRACK/'outer.csv')
    ids=sorted(set(WIDE+list(STRIPS)))
    for n,frame in grab(ids,crop=False):
        if n in WIDE:M=WORLD@np.linalg.inv(lens(n))
        elif n in donors:M=WORLD@np.linalg.inv(donors[n])
        else:continue
        support=aperture(n,frame)
        mask=c.distanceTransform(support,c.DIST_L2,3)
        score=smooth(mask/22.)*nmap(n,{4282:1.,4327:1.,4328:1.,4410:1.,4430:.83,4478:.37,4515:.24,4519:.07})
        x,y,W,H=c.boundingRect(support)
        A=M@mat(x,y)
        p=np.floor(A[:2,2]).astype(int)
        q=np.ceil(A[:2,2]+A[0,0]*D([W,H])).astype(int)
        x0,y0=np.maximum([0,0],p)
        x1,y1=np.minimum([w,h],q)
        if x1<=x0 or y1<=y0:continue
        region=np.s_[y0:y1,x0:x1]
        T=(mat(-x0,-y0)@A)[:2]
        size=x1-x0,y1-y0
        coef=c.warpAffine(score[y:y+H,x:x+W],T,size)
        sample=c.warpAffine(frame[y:y+H,x:x+W],T,size,flags=c.INTER_CUBIC)
        weight[region]+=coef
        local=colour[region]
        for k in range(3):local[:,:,k]+=coef*sample[:,:,k]
        print('fringe',n,flush=True)
    valid=weight>.008
    for k in range(3):colour[:,:,k]/=np.maximum(.008,weight)
    save(material('fringe'),u8(colour))
    save(material('fringe_mask'),np.uint8(valid)*255)
def merge():
    src=read(material('field_samples'))
    old=read(material('field_known'))
    patch=read(material('fringe'))
    keep=read(material('fringe_mask'))
    use=unit(c.distanceTransform(keep,c.DIST_L2,3)/26.)
    old_valid=unit(c.distanceTransform(old,c.DIST_L2,3)/24.)
    x=(np.arange(SIZE[0],dtype=P)[None,:]-WORLD[0,2])/WORLD[0,0]
    y=(np.arange(SIZE[1],dtype=P)[:,None]-WORLD[1,2])/WORLD[0,0]
    sweep=smooth((x-1490.)/196.)
    upper=smooth((-y-6.)/90.)
    lower=smooth((y-950.)/140.)*smooth((439.-x)/92.)
    replace=np.maximum(np.maximum(sweep,upper),lower)
    coeff=P(unit((1.-old_valid) +use*replace))
    coeff[keep==0]=0.
    coeff[(old==0)&(keep>0)]=1.
    out=c.blendLinear(patch,src,coeff,1.-coeff)
    live=np.maximum(old,keep)
    save(material('both'),out)
    save(material('both_known'),live)
def finish():
    field=read(material('both'))
    known=read(material('both_known'))
    h,w=known.shape
    # Local continuation into the uncovered outer limits. The sharp
    # pigment is preserved on both sides of the fill.
    size=(w//4,h//4)
    down=lambda p:c.resize(p,size,interpolation=c.INTER_AREA)
    m=P(down(known))/255.
    guide=P(down(field))/np.maximum(.002,m[:,:,None])
    fill=u8(carry(guide,unit(m*1.3)))
    paper=c.resize(fill,(w,h),interpolation=c.INTER_CUBIC)
    field[known==0]=paper[known==0]
    save(material('guide'),field)
def run(build):
    if build:collect()
    merge()
    finish()
if __name__=='__main__':run('--reuse' not in sys.argv)
