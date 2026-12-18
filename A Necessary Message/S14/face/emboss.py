"""A second optical pass for details crossing the eyelids, lower
filaments and reflected gold. Fit a regularized differential warp to
the dry brush contour, rejecting translucent typing and soft focus.
No image information is added to the master drawing."""
from lightplates import *
FINE=(216,63)
INSET=C/'etchings';INSET.mkdir(exist_ok=True)
def bend_strokes(art,n,v,room,prior,soft,eye):
    # The lens is sampled between camera points. Fit on a half size
    # screen, with displacements still expressed in drawing pixels.
    F=(1440,417)
    ref=P(small(gray(art),F))
    hold=unit(small(mask(),F))
    hold*=unit(1.-.59*zoom(soft,F)-.8*zoom(eye,F))
    surf=zoom(v,F)
    tone=zoom(room,F)
    light=unit(zoom(prior,F))
    result=np.zeros((FINE[1],FINE[0],2),np.float32)
    raw=small(P(original()),F)
    field=grid(*F)
    def avg(z):
        return blur(small(z,FINE),.61)
    for i in range(3):
        sample=field+(surf+zoom(result,F))*.75
        view=c.remap(raw,sample,None,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
        # Isolate the positional error after applying the lens radiance.
        output=(255.-view)*light+view+tone
        y=c.cvtColor(output,c.COLOR_BGR2GRAY)
        d=ref-y
        # Forbid broad brightness impulses from pulling nearby edges.
        offset=zoom(blur(small(d*hold,(109,31)),.77),(1440,417))
        d-=.70*offset
        gx,gy=slope(y)
        gx*=.75;gy*=.75
        w=hold/(1.+np.square(d/(23.-3.*i)))
        a=avg(gx*gx*w);b=avg(gy*gy*w);f=avg(gx*gy*w)
        dx=avg(gx*d*w);dy=avg(gy*d*w)
        # The lower bound resists arbitrary shifts of a flat wash.
        reg=2.54+.065*(a+b)
        h=a+reg;g=b+reg
        delta=np.maximum(1.,h*g-f*f)
        uv=np.dstack([(g*dx-f*dy)/delta,(h*dy-f*dx)/delta])
        step=unit(zoom(soft,FINE))[:,:,None]
        result+=np.clip(uv,-.72,.72)*(1.04-.43*step)
        result=.865*result+.09*blur(result,.84)
        result=np.clip(result,-1.78,1.78)
    return result
def regrade(target,image,beam,tone):
    # Use the previous exposure as a prior. Reject any local estimate
    # in an area where the lettering is opaque.
    filled=u8(flood(image,beam,tone))
    delta=illuminate(filled,target,mask(),V)
    return tone+np.clip(delta,-11.,11.)*.84
def painting_fields(n,cam):
    original_motion=P(cam['uv'])
    beam,fill=sample_lamps(n)
    fine=INSET/f'{n}.npz'
    if fine.is_file():
        with np.load(fine) as book:
            motion=zoom(original_motion,FINE)+P(book['detail'])
            fill=P(book['tint'])
    else:motion=original_motion
    paint=glass(original(),motion,P(cam['soft'])/255.,P(cam['eye'])/255.)
    return paint,motion,beam,fill
def extract(ids):
    art=original()
    t=time.monotonic()
    rows=[];pins=[]
    for n,shot in shots(ids):
        with getcam(n) as cam:
            old=rebuild(cam)
            v=P(cam['uv'])
            soft=P(cam['soft'])/255.
            eye=P(cam['eye'])/255.
        b,g=sample_lamps(n)
        delta=bend_strokes(shot,n,v,g,b,soft,eye)
        changed=glass(art,zoom(v,FINE)+delta,soft,eye)
        fill=regrade(shot,changed,b,g)
        before=u8(flood(old,b,g))
        after=u8(flood(changed,b,fill))
        def metric(a):
            d=P(gray(c.absdiff(a,shot)))
            result=[]
            for region in (np.s_[:,:],np.s_[173:287,778:1170],np.s_[0:390,1160:1690]):
                m=mask()[region]
                result.append((d[region]*m).sum()/m.sum())
            return result
        values=[n,*metric(before),*metric(after),np.percentile(abs(delta),95)]
        rows.append(values)
        if n%6==0 or n in (5301,5313,5344,5356,5374) or len(ids)<8:print(n,'before 3, after 3, lens',np.round(values[1:],4),'elapsed',round(time.monotonic()-t,1),flush=True)
        np.savez_compressed(INSET/f'{n}.npz',detail=delta.astype('float16'),tint=fill.astype('float16'))
        if n in (5301,5313,5344,5356,5374):
            cut=np.s_[121:284,993:1211]
            panel=np.hstack([shot[cut],before[cut],after[cut],u8(120.+(P(shot[cut])-P(before[cut]))*3.),u8(120.+(P(shot[cut])-P(after[cut]))*3.)])
            pins.append(panel)
    if len(pins)>1:save(F/'lashes.jpg',np.vstack(pins))
    if len(ids)>12:np.savetxt(C/'detail.csv',rows,fmt='%.6f',delimiter=',',header='frame,maeBefore,eyeBefore,rightBefore,maeAfter,eyeAfter,rightAfter,delta95')
if __name__=='__main__':extract([int(n) for n in sys.argv[1:]] or seq())
