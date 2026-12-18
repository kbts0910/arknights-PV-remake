"""Project clean, independently movable optical highlights. Use large
diffuse estimates within each analytic aperture, keeping fine strands
out of the light plates. Preserve the local pigment response beneath."""
from lumen import *
def ambient(n,a,energy,grade):
    raw=small(P(a),V)
    space=255.-raw
    # The saturated hair cannot measure a light passing in front of it.
    # Give more confidence to darker ink a little way to either side.
    ratio=(space*space)/(48.**2+space*space)
    valid=small(mask(),V)
    w=ratio*ratio*valid[:,:,None]
    b=unit(energy+grade*space/(34.**2+space*space))
    # Smooth and extend through the occluded area using local moments.
    def balance(r):
        glow=blur(w*b,r)
        den=blur(w,r)
        return glow/(.024+den)
    narrow=balance(2.6)
    wide=balance(6.8)
    x,y=grid_low()
    # The upper orb and the crescent emerge close to the right edge.
    # Preserve their shape while allowing the ambient wash to be smooth.
    m=smooth((x-1310.)/377.)*smooth((n-5328.)/16.)
    core=wide+(narrow-wide)*m[:,:,None]
    high=core.max(2)
    # A lamp is independent of the figure's paint, including the amber
    # reflection moving along the jaw. Its RGB is estimated over an area.
    rgb=core/np.maximum(.027,high[:,:,None])
    colour=P([25.,27.,28.])+P([213.,217.,224.])*rgb
    k=.57+.14*m+.09*smooth((high-.47)/.32)
    al=unit((high-.019)*k)
    al*=smooth((n-5326.)/5.)
    # Filtration through a single translucent sheet is limited by the
    # local dynamic range. A broad envelope avoids dark fringes where
    # pale, thin curls cross an orange patch of the lens.
    upper=blur(spread(raw,3),1.9)
    lower=blur(shrink(raw,3),1.9)
    bright=unit((upper+(255.-upper)*energy+grade+2.)/255.)
    dim=unit((lower+(255.-lower)*energy+grade-1.5)/255.)
    bright=blur(bright,1.23)
    dim=blur(dim,1.23)
    limit=unit(1.-(bright-dim).max(2))
    al=np.minimum(al,limit*.98+.02)
    g=np.maximum(.003,al[:,:,None])
    cmin=255.*unit(1.-(1.-bright)/g)
    cmax=255.*unit(dim/g)
    colour=np.maximum(cmin,np.minimum(cmax,colour))
    return colour,al
def sheets(n,a,beam,grade):
    if n<5327:return []
    colour,value=ambient(n,a,beam,grade)
    field=-np.log(np.maximum(.042,1.-value))
    strips=[]
    for i,(name,weight) in enumerate(weights(n).items()):
        if np.max(weight)<.01:continue
        intensity=field*weight
        local=1.-np.exp(-intensity)
        if name=='Haze':local*=.56
        alpha=unit(zoom(local,RAD))
        alpha[alpha<.002]=0.
        x,y,w,h=c.boundingRect(np.uint8(alpha>.002))
        if not h or not w:continue
        tone=colour.copy()
        # A broad golden core spans the lower collar only briefly.
        # Each sprite's color still follows the large-scale exposure.
        if name!='Haze':
            tone=.97*tone+.03*blur(tone,5.6)
        left=max(0,x-2);top=max(0,y-2)
        area=np.s_[top:y+h+2,left:x+w+2]
        plate=flat_board(zoom(tone,RAD)[area],alpha[area])
        strips.append((name,i,plate,left*4.-5.5,top*4.-5.5,4.))
    return strips
def transfer(plates):
    # Each lamp has straight alpha and normal over. Derive the total
    # transmission in its own low-resolution grid before enlarging it.
    rgb=np.zeros((RAD[1],RAD[0],3),np.float32)
    tr=np.ones((RAD[1],RAD[0]),np.float32)
    for key,i,src,x,y,s in plates:
        assert abs(s-4.)<.001
        u=round((x+5.5)/4.);v=round((y+5.5)/4.)
        tex=P(src[1:-1,1:-1])
        a=tex[:,:,3]*(1./255.)
        clip=np.s_[v:v+a.shape[0],u:u+a.shape[1]]
        rgb[clip]+=a[:,:,None]*(tex[:,:,:3]-rgb[clip])
        tr[clip]*=1.-a
    return c.resize(rgb,D,interpolation=c.INTER_LINEAR),c.resize(tr,D,interpolation=c.INTER_LINEAR)
def project_lights(n,a,lighting=None):
    energy,fill=sample_lamps(n) if lighting is None else lighting
    plates=sheets(n,a,energy,fill)
    base=flood(a,energy,fill)
    if not plates:return u8(base),plates
    light,opacity=transfer(plates)
    # Projection depends on the pigment and measured lens response.
    # No hair, type or collar geometry occurs in the light emission.
    pigment=(base-light)/np.maximum(.035,opacity[:,:,None])
    return u8(pigment),plates
def review(ids):
    stats=[];t=time.monotonic()
    for n,q in shots(ids):
        with getcam(n) as camera:a=rebuild(camera)
        energy,fill=sample_lamps(n)
        pred=u8(flood(a,energy,fill))
        raw,plates=project_lights(n,a)
        final=raw.copy()
        zero=np.zeros_like(raw)
        panels=[]
        for name,i,pic,x,y,s in plates:
            draw(final,pic,(x,y+6.,s,1.,0.),262)
            draw(zero,pic,(x,y+6.,s,1.,0.),262)
            b=np.zeros_like(raw)
            draw(b,pic,(x,y+6.,s,1.,0.),262)
            thumb=small(b,(480,139))
            c.putText(thumb,name,(5,16),0,.43,(128,186,231),1,c.LINE_AA)
            panels.append(thumb)
        err=c.absdiff(pred,final)
        measure=lambda im:float((P(gray(c.absdiff(q,im)))*mask()).sum()/mask().sum())
        print(n,round(measure(pred),3),round(measure(final),3),'parts',len(plates),'delta',np.round([err.mean(),np.percentile(err,99),np.percentile(err,99.9)],3),'sec',round(time.monotonic()-t,1),flush=True)
        if len(panels):
            panels+=([panels[0]*0]*(-len(panels)%3))
            save(F/f'pulse_{n}.jpg',np.vstack([np.hstack(panels[i:i+3]) for i in range(0,len(panels),3)]))
            save(F/f'pure_{n}.jpg',np.vstack([raw,zero,final,u8(P(err)*8.)]))
if __name__=='__main__':review([int(n) for n in sys.argv[1:]] or [5301,5334,5344,5356,5366,5374])
