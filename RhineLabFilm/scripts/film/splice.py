"""Electronic failure at the projector head. Deform the glass layer only."""
from lens import *
from timeline import TORN

@lru_cache(maxsize=1)
def tear_map():
    # Sparse correspondences between a warped aperture and the original
    # geometry. Thin-plate spline; the coarse grid is upsampled for remap.
    controls=np.array([
        (4,12,50,73),(44,5,149,118),(105,7,177,118),(181,58,200,122),
        (100,143,159,193),(85,207,164,225),(136,166,173,198),
        (213,67,232,128),(294,147,296,190),(207,210,232,248),
        (180,242,229,278),(334,182,340,223),(346,120,344,163),
        (325,60,327,120),(243,18,273,92),(366,82,364,122),
        (408,51,386,119),(465,99,425,152),(524,79,455,138),
        (565,45,473,109),(524,0,452,83),(414,0,400,83),(584,121,485,158),
        (101,276,173,298),(248,274,258,302),(360,280,362,306),(522,280,503,302),
        (395,169,390,209),(533,170,483,208),(591,278,531,300),
        (590,12,493,78),(0,284,117,303),(2,168,95,212)
    ],dtype='float64')/596
    p=controls[:,:2];n=len(p)
    def radial(q):
        sq=np.sum((p[None,:,:]-q[:,None,:])**2,axis=-1)
        return sq*np.log(sq+1e-10)
    def aff(q):return np.column_stack([np.ones(len(q)),q])
    L=np.block([[radial(p)+np.eye(n)*.00087,aff(p)],[aff(p).T,np.zeros((3,3))]])
    coef=np.linalg.solve(L,np.vstack([controls[:,2:],np.zeros((3,2))]))
    yy,xx=np.mgrid[0:135,0:240]
    xy=np.stack((xx.ravel()+.5,yy.ravel()+.5),axis=1)/240
    xy[:,1]=np.minimum(xy[:,1],560/596-xy[:,1])
    coarse=np.hstack([radial(xy),aff(xy)])@coef
    maps=cv.resize(coarse.reshape(135,240,2).astype('float32')*1920-.5,(W,H),interpolation=cv.INTER_CUBIC)
    return cv.split(maps)

def burst(a,f):
    rng=np.random.default_rng(f)
    if f in (7441,7442,7443,7444):
        x,y=tear_map()
        error=[43,4,29,.51][f-7441]
        x=x+rng.standard_normal((H,1),dtype='float32')*error*.156
        y=y+rng.standard_normal((1,W),dtype='float32')*error
        if f in (7441,7443):
            y=y+39*np.sin(X*.0067+f)
        a=remap(a,x,y)
    if f==7445:
        x=X-960;y=Y-540
        d=(x*x+y*y)/960**2
        a=remap(a,960+x/(1+.22*d*d),540+y/(1+.29*d*d))
    # Hard clipping of the incandescent amber, but with separate knees
    # for the plastic and the orange guide.
    white=f in (7439,7441,7442,7443,7444,7445,7446)
    if white:
        b,g,r=cv.split(a)
        curve0=cv.LUT(a,to8(np.interp(U,[0,6,26,37,52,72,96,124,173,252],[0,0,15,26,64,142,206,248,252,255])))
        diff=cv.subtract(r,g)
        tint=clip((diff.astype('float32')-19)/63)*clip(r.astype('float32')/136.)
        base=wash(curve0,(29,232 if f<7444 or f==7446 else 192,246),tint)
        if f in (7439,7441,7442,7443,7446):
            u=1. if f not in (7441,7442,7443) else 0.
            y=Y+4*np.sin(X*.008)
            if u:
                streak=np.maximum(np.exp(-((y-571)/26)**2),np.exp(-((y-657)/24)**2))
                streak*=smooth((X-304)/83)*smooth((1624-X)/343)
                if f==7446:streak*=.15
            else:
                streak=mask(1281,5,229,574,35)+mask(877,806,192,421,37)+mask(1676,68,313,384,64)
                streak=np.minimum(streak,.99)
            gate0=clip(g.astype('float32')/35)
            base=wash(base,(249,251,255),streak*gate0*.96)
        if f==7439:
            depth=(Y-618+X*.029)
            trail=spot(1486,601,460,95)*np.exp(-np.abs(depth)/46)
            beam=rng.random((H,W),dtype='float32')**6*trail*469
            base=cv.add(base,cv.merge((to8(beam*.45),to8(beam*.693),to8(beam))))
        if f not in (7444,7445):
            base=halo(base,.253,142,14.)
        a=grain(base,f,5.54)
    if f in (7440,7447):
        error=43 if f==7440 else 10.6
        u=X+rng.standard_normal((H,1),dtype='float32')*.68
        v=Y+rng.standard_normal((1,W),dtype='float32')*error*.62
        if f==7440:v=v+13*np.sin(X*.023)
        a=remap(a,u,v)
        a=blur(a,.71,1.35)
        a=look(a,[0,25,64,112,180,255],[0,12,68,139,211,255])
    return a

def fault(f):
    # Both layers come from the same animated Blender geometry.
    base=read('transfer_clean',f)
    data=read('transfer_type',f)
    rng=np.random.default_rng(f)
    fine=rng.standard_normal((H,1),dtype='float32')
    wind=cv.resize(rng.standard_normal((51,1),dtype='float32'),(1,H),interpolation=cv.INTER_CUBIC)
    if f in (7517,7518):
        d=1. if f==7517 else .081
        y=Y+2.42*wind
        x=X+(fine*13+36*wind+np.cos(Y*.042)*47)*d
        if f==7517:
            x=(x-960)*(.717+wind*.056)+996
            y=y+18.*wind
        a=remap(base,x,y,cv.BORDER_CONSTANT)
        a=blur(a,4*d,.61)
    elif f in (7526,7529,7563):
        # A three-gun picture tube momentarily loses convergence.
        x=X+fine*8.5+wind*3.88+.285*(Y-540)
        y=Y+np.sin(X*.0047+.7)*23.
        if f==7526:
            x=x-(Y-540)*.07+(X-960)*.099-54
            y=y+32-52*np.cos((X-550)*.0031)
        else:
            x=x-149+(X-960)*.048
            y=y+.088*(X-960)-(21 if f==7563 else 8)
        a=remap(base,x,y,cv.BORDER_CONSTANT)
        b,g,r=cv.split(blur(a,4.29,2.36))
        m=cv.merge((np.roll(b,12,0),np.roll(g,-10,0),np.roll(r,9,0)))
        a=blend(a,m,.76)
        a=cv.addWeighted(a,1.38,blur(a,19),.11,0)
        w=cv.LUT(a[:,:,1],clip(U/24))
        d=grain(a,f,31.6)
        a=blend(a,d,w)
    else:
        # A horizontal time-base jump, unevenly repeated blocks and a noisy
        # colour test on the lower right.
        x=X+fine*21+wind*7.1+121
        y=Y-137.+43*np.sin(X*.0036)
        a=remap(base,x,y,cv.BORDER_CONSTANT)
        a=blur(a,13,.39)
        blocks=[(936,155,874,306),(935,472,889,461),(0,422,99,119),
                (0,807,936,56),(1788,851,151,70),(31,855,1325,12)]
        for i,(u,v,w,h) in enumerate(blocks):
            w=min(w,W-u)
            block=base[v:v+h,u:u+w]
            index=rng.integers(max(0,u-499),min(W,u+502),size=h//37+1)
            src=base[np.arange(v,v+h),index[np.arange(h)//37]]
            sub=np.repeat(src[:,None,:],w,axis=1)
            colors=cv.resize(rng.random((max(3,h//26),4,3),dtype='float32')*93,(w,h),interpolation=cv.INTER_NEAREST)
            if i==1:colors[:79]+=42
            draw=cv.add(sub,to8(colors))
            draw=cv.addWeighted(draw,.67,block,.32,0)
            a[v:v+h,u:u+w]=draw
        a=remap(a,X+fine*13,Y)
    return over(gate(a,146,934),data)
def collapse(a,f):
    u=X-960;v=Y-540
    if f==7656:
        x=960+(u-169)*.844+16*np.sin(Y*.024)
        return remap(a,x,Y,cv.BORDER_CONSTANT)
    if f==7657:
        x=476+(u-54)*.492+14*np.sin(v*.027)+.066*(Y-442)
        y=578+v*1.19+.018*u
        return blur(remap(a,x,y,cv.BORDER_CONSTANT),2.232,.37)
    n=f-7658
    q=[.227,.099,.046,.014,.001][n]
    y=538+v*[1.23,1.75,2.4,3.15,2.97][n]
    x=[82,72,74,23,84][n]+(X-1430)*q+np.sin(v*.015)*7
    b=remap(a,x,y,cv.BORDER_CONSTANT)
    if f>7658:
        # The final magnetic trace is drawn from a single vertical strip of
        # the last ring. The chroma signal drops out before the white pulse.
        track=cv.resize(a[:,[384,406,411,504][n-1]:[385,407,412,505][n-1]],(W,H))
        trace=remap(track,X,446+v*(2.6 if n==4 else 5.6),cv.BORDER_CONSTANT)
        b=cv.addWeighted(b,.22,trace,[0,.085,.1,.22,.547][n],0)
    else:b=cv.convertScaleAbs(b,alpha=.43)
    scan=np.maximum(np.sin((Y-5)*np.pi/21),0)**17*curve(f,(7658,9),(7659,22),(7661,33),(7662,35))
    line=to8(scan*(.5+.5*np.cos(X/623+f))*.465)
    return cv.add(b,cv.cvtColor(line,cv.COLOR_GRAY2BGR))

def transfer(a,f):
    if f in TORN:return fault(f)
    if f<=7447:return burst(a,f)
    if f>=7656:return collapse(a,f)
    reverse=f in (7527,7528) or f>=7553 and f not in (7561,7583)
    if f in (7551,7560,7582):return blur(a,.47)
    if reverse:
        c=look(a,[0,16,36,58,78,104,141,188,242,255],[0,9,21,43,69,101,166,211,247,255])
    else:
        c=look(a,[0,15,29,45,63,98,125,177,231,255],[0,10,19,28,49,104,139,199,242,255])
    d=blur(c,curve(f,(7448,.617),(7476,.413),(7516,.362),(7554,.386),(7655,.351)))
    # Protect the hand stroke and the graphic type near the right margin.
    if f>=7489:
        roi=np.s_[265:586,1306:1848]
        d[roi]=blend(d[roi],blur(a[roi],.48),mask(1309,265,539,317,19)[roi])
    d=halo(d,.034,139,4.5)
    return gate(grain(d,f,1.29),146,934)
