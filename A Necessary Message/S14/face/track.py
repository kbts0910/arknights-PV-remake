"""Leverage a second exposure on black to recover the optical flare.
Track relative irradiance in a reduced set of samples. The translucent
forms remain separate, outside the painting's displacement mesh."""
from sun import *
from panel import sample_press
DOWNSIZE=(320,93)
def reduce_lamp(base,q,mask):
    x=255.-P(base)
    y=P(q)-P(base)
    w=mask[:,:,None]
    confidence=small(x*x*w,DOWNSIZE)
    gr=small(x*y*w,DOWNSIZE)/(confidence+31.)
    k=blur(confidence,1.43)
    v=blur(confidence*gr,1.43)/(k+16.)
    err=abs(gr-v)
    m=confidence/(1.+np.square(err/.23))
    f=blur(gr*m,1.23)/(blur(m,1.23)+37.)
    return unit(f),unit(k*.000056)
def expose():
    entries=iris()
    nil=np.zeros((H,W,3),np.uint8)
    for k in LIGHTNAMES:
        ob=entries[k];n,x,y,s,op,r=ob['keys'][0]
        draw(nil,sprite(k),[x,y,s,op,r],origin=262)
    return nil
def matches(layer,stencil,name):
    # Match each light separately, starting from the black exposure.
    source=stencil[:,:,1]-.18*stencil[:,:,0]+.12*stencil[:,:,2]
    image=layer[:,:,1]-.18*layer[:,:,0]+.12*layer[:,:,2]
    if name=='Crown':
        loc=np.s_[0:61,230:284]
    elif name=='Crescent':
        loc=np.s_[17:67,288:316]
    else:loc=np.s_[35:91,235:287]
    y,x=loc
    M,PAD=35,24
    overall=np.zeros((2*PAD+1,2*M+1),np.float32)
    for k,weight in [(17.,.43),(5.,.57)]:
        tone=(image-blur(image,k))
        depth=(source-blur(source,k))[loc]
        sub=c.copyMakeBorder(tone,PAD,PAD,M,M,c.BORDER_REPLICATE)
        q=sub[y.start:y.stop+2*PAD,x.start:x.stop+2*M]
        corr=c.matchTemplate(q,depth,c.TM_CCOEFF_NORMED)
        overall+=weight*corr
    return overall
def stabilize(costs):
    # Enforce continuity without imposing a fixed velocity.
    gate=costs.shape
    y,x=np.indices(gate[1:])
    y=y-gate[1]//2;x=x-gate[2]//2
    ox=oy=0.
    route=[]
    for q in costs[::-1]:
        dist=(x-ox)**2+(y-oy)**2
        value=q-.0036*dist-.00012*(x*x+y*y)
        i,j=np.unravel_index(value.argmax(),value.shape)
        ox=x[i,j];oy=y[i,j]
        route.append([ox*6.,oy*6.,q[i,j]])
    return np.array(route[::-1])
def survey_motion():
    ink=sample_press()
    mask=1.-spread(P(ink>.02),6)
    mask[:4]=0.;mask[-5:]=0.
    base=read(M/'portrait.png')
    guide=blur(P(small(expose(),DOWNSIZE))*(1./255.),1.16)
    dates=[];fields=[];weights=[];sheet=[]
    for n,q in shots(range(5327,5375)):
        light,confidence=reduce_lamp(base,q,mask)
        dates.append(n)
        fields.append(light);weights.append(confidence)
        if n%2==0:
            view=u8(255.*light[:,145:])
            tile=fit(view,1.5)
            c.putText(tile,str(n),(6,17),0,.44,(138,186,224),1,c.LINE_AA)
            sheet.append(tile)
    save(F/'luminous.jpg',np.vstack([np.hstack(sheet[i:i+4]) for i in range(0,len(sheet),4)]))
    tracks=[]
    for name in ['Crown','LowerFlame','Crescent']:
        scores=np.stack([matches(z,guide,name) for z in fields])
        t=stabilize(scores)
        tracks.append(t)
    samples=np.column_stack([dates,*tracks])
    np.savetxt(C/'orbits.csv',samples,fmt='%.5f',delimiter=',',header='frame,crown_x,crown_y,crown_corr,lower_x,lower_y,lower_corr,crescent_x,crescent_y,crescent_corr')
    np.savez_compressed(C/'luminous.npz',flame=fields,weight=weights,n=dates,guide=guide)
    for row in samples:
        if int(row[0])%3==0 or row[0]>5370:print(np.round(row,2),flush=True)
if __name__=='__main__':survey_motion()
