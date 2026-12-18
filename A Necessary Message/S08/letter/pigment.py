"""Remove type and passing sleet from the two sampled paint fields.
Use only fixed drawing samples with the light excluded. Areas uncovered in
the later establishing view supply a small section of the lantern.
"""
from rig import *
TOP=86
HEIGHT=962
SHAPE=(HEIGHT,1920)
PLATES=([2876,2879,2884,2890,2896,2900,2902,2908,2913,2919,2925,2931,2938,2944,2949,2954,2958],
        [2959,2960,2961,2963,2964,2966,2968,2970,2973,2980,2987,2995,3000,3008,3019,3029,3039,3049,3056,3061])
def sample_masks(n):
    mask=np.ones((816,1920),np.uint8)
    mask[:3]=0
    mask[-3:]=0
    if n<2958:
        mask[343:467,120:329]=0
        mask[437:570,43:544]=0
        mask[522:723,163:298]=0
        if n>=2882:mask[518:739,300:536]=0
        if n>=2889:mask[525:738,461:1042]=0
    elif n==2958:
        mask[129:305,45:450]=0
        mask[332:437,105:349]=0
    elif n==2959:
        mask[133:255,87:407]=0
    else:
        mask[:235,:722]=0
        if n>=2965:mask[139:346,:517]=0
        if n>=2971:mask[387:,:1100]=0
    return warp(mask,mat(0,TOP-move(n)),(1920,HEIGHT),interp=c.INTER_NEAREST)
def fused(images,masks,rows=60):
    # A low-trimmed statistic suppresses snow glints. Match colour from
    # the same registered exposure throughout each selected pixel.
    out=np.zeros((*SHAPE,3),np.float32)
    count=np.sum(masks,axis=0,dtype=np.int16)
    for y in range(0,HEIGHT,rows):
        z=slice(y,y+rows)
        valid=count[z]
        err=np.stack([im[z,:,1].astype(np.int16)+(1-m[z].astype(np.int16))*400 for im,m in zip(images,masks)])
        order=np.argsort(err,axis=0)
        first=(valid*.235).astype(np.int32)
        last=np.maximum(first+1,(valid*.61).astype(np.int32))
        block=np.stack([im[z] for im in images])
        for k in range(int(last.max())):
            weight=((first<=k)&(k<last))/(last-first)
            current=np.take_along_axis(block,order[k:k+1,:,:,None],axis=0)[0]
            out[z]+=current.astype(np.float32)*weight[:,:,None]
    return out,count
def broad(shot):
    # Later wide-angle view. Register into the pose at F2900 or F3000.
    instant=(3062,3277)[shot]
    pic=frames([instant])[instant][132:948]
    s,x,y=[(2.66669,-1770.3,-452.59),(2.17489,-1366.84,-116.0)][shot]
    M=np.float64([[s,0,x],[0,s,y+TOP],[0,0,1]])
    out=warp(pic,M,(1920,HEIGHT),c.BORDER_REPLICATE,c.INTER_CUBIC).astype('float32')
    if shot:
        # The epilogue already has a second stanza. Use the first camp view for
        # those strips and the lantern only from the later, higher camera.
        clean=frames([3062])[3062][132:948]
        Q=np.float64([[2.17478,0,-1366.38],[0,2.17478,187.02+TOP],[0,0,1]])
        block=warp(clean,Q,(1920,HEIGHT),c.BORDER_REPLICATE,c.INTER_CUBIC).astype('float32')
        y=TOP+184
        out[y:,:]=block[y:,:]
        out[TOP+127:y,:243]=block[TOP+189:TOP+189+y-TOP-127,:243]
    return out
def repair(plate,weight,under):
    # Calibrate colour in a low-pass neighbourhood around each occlusion.
    good=weight>0
    offset=plate-under
    prem=blur(np.clip(offset,-18.,18.)*good[:,:,None],18.)
    local=blur(good.astype(np.float32),18.)
    diff=prem/np.maximum(.15,local[:,:,None])
    patch=under+diff
    a=blur(smooth(weight.astype(np.float32)/1.4),1.4)
    a[~good]=0.
    scene=plate*a[:,:,None]+patch*(1.-a[:,:,None])
    return scene
def assemble(shot):
    images,masks=[],[]
    for n,f in grab(PLATES[shot],crop=False):
        images.append(canvas(n,f))
        masks.append(sample_masks(n))
    scene,confidence=fused(images,masks)
    under=broad(shot)
    corrected=repair(scene,confidence,under)
    print('pigments',shot,int((confidence==0).sum()),flush=True)
    x,y=coords(HEIGHT)
    y-=TOP
    def defrost(strokes):
        nonlocal corrected
        # Remove the soft footprint of slow-moving oblique slashes before
        # the moving pupils of light are projected from their own layer.
        for a,b,w,h in strokes:
            v=((x-a)*.87-(y-b)*.49)/w
            u=((x-a)*.49+(y-b)*.87)/h
            gate=smooth((1.4-v*v-u*u)/.75)
            delta=blur(corrected-under,2.7)
            alpha=smooth((delta[:,:,1]-3.)/14.)*gate
            corrected+=(under-corrected)*alpha[:,:,None]
    defrost(([(105,503,86,26),(599,601,132,44),(454,536,65,51)],
       [(641,575,164,37),(632,641,173,36),(581,756,139,28),(378,632,112,38)])[shot])
    if shot:
        # Reconnect the painted horizontal strokes around the lamp and
        # reconstruct the lantern face using its clean pre-title exposure.
        clean=frames([3062])[3062][132:948]
        Q=np.float64([[2.17478,0,-1366.38],[0,2.17478,187.02+TOP],[0,0,1]])
        clear=warp(clean,Q,(1920,HEIGHT),c.BORDER_REPLICATE,c.INTER_CUBIC).astype('float32')
        fade=smooth((y-155.)/38.)*smooth((318.-y)/36.)*smooth((248.-x)/23.)
        corrected+=(clear-corrected)*fade[:,:,None]
        fade=smooth((183.-y)/11.)*smooth((y-61.)/15.)*smooth((241.-x)/31.)
        corrected+=(P(images[0])-corrected)*fade[:,:,None]
    if not shot:
        # A pair of flakes partly masked by the first capital. Heal
        # its left edge with paint from adjacent exposures of the same brush.
        gain=smooth((84.-abs(x-49.))/13.)*smooth((62.-abs(y-533.))/23.)
        near=P(images[0])
        corrected+=(near-corrected)*gain[:,:,None]
        gain=smooth((90.-x)/32.)*smooth((51.-abs(y-490.))/22.)
        corrected+=(P(images[8])-corrected)*gain[:,:,None]
        gain=smooth((130.-abs(x-634.))/46.)*smooth((55.-abs(y-653.))/22.)
        corrected+=(P(images[11])-corrected)*gain[:,:,None]
    else:
        # The small flake on the left passes the sentry in both cuts.
        # Use the other camera's view of the hood to detach it.
        offset=mat(0.,TOP)@np.linalg.inv(np.float64([[1.22650,0,-94.76],[0,1.22650,-682.08],[0,0,1]]))@mat(0.,-TOP)
        clean=warp(read(MATS/'paint_0.png'),offset,(1920,HEIGHT),c.BORDER_REPLICATE,c.INTER_CUBIC)
        gain=smooth((74.-abs(x-159.))/25.)*smooth((41.-abs(y-767.))/16.)
        corrected+=(P(clean)-corrected)*gain[:,:,None]
    # Clamp the overscan outside the active region to nearest clean fibres.
    a,b=SECTION[shot]
    lo=int(np.ceil(TOP-move(b)))+4
    hi=int(np.floor(TOP-move(max(a,2876))))+811
    corrected[:lo]=corrected[lo:lo+1]
    corrected[hi:]=corrected[hi-1:hi]
    result=u8(corrected+.32*(corrected-blur(corrected,.85)))
    save(MATS/f'paint_{shot}.png',result)
    save(STUDY/f'coverage_{shot}.png',u8(confidence*15.))
    # Diagnostic only, never a layer source.
    save(STUDY/f'tint_{shot}.jpg',u8(128.+(corrected-under)*1.25))
    return result
def compare(shot,painting):
    examples=[(2877,2886,2900,2918,2937,2957),(2959,2963,2970,2985,3015,3045,3061)][shot]
    strips=[]
    for n,im in grab(examples,crop=False):
        pred=screen(n,painting)
        target=im[132:948]
        err=target.astype('float32')-pred.astype('float32')
        strips.append(c.resize(u8(err*2.1+32.),(640,272),interpolation=c.INTER_AREA))
        print(n,'MAE',np.abs(err).mean().round(3),np.abs(err[:,1120:]).mean().round(3),flush=True)
    save(STUDY/f'flares_{shot}.jpg',np.vstack(strips))
if __name__=='__main__':
    for i in (0,1):compare(i,assemble(i))
