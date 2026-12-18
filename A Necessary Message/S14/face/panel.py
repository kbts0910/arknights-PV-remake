"""Portrait painting underneath the type. Define the crossing diagonals
and the pale lower loop independently from the whites of the eye."""
from extract import *
from thermal import heat,bend
def mark(target,values,weight=6):
    c.polylines(target,[np.rint(values).astype('int32')],False,255,weight,c.LINE_AA)
def q0(a):
    b=P(a[:,:,0]);g=P(a[:,:,1]);r=P(a[:,:,2])
    return np.minimum(np.minimum(b,g),r)
def engraving():
    raw=read(M/'litho.png')
    v=lay_type(raw)
    w=np.zeros((H,W),'uint8')
    for x in (832,922):
        mark(w,[(x,250),(x,321)],16)
        mark(w,[(x-16,246),(x+16,246)],6)
        mark(w,[(x-16,324),(x+16,324)],6)
    mark(w,[(831,324),(870,270),(896,229)],10)
    mark(w,[(878,255),(922,325)],7)
    mark(w,[(944,238),(949,248),(947,259)],14)
    mark(w,[(1026,265),(1030,254),(1017,247),(997,245),(979,248),(969,255),(974,267),(991,273),(1020,283),(1036,291),(1036,303),(1024,318),(1007,326),(988,325),(977,319),(967,308),(966,297)],15)
    # Warm paper has a high luminance but has almost no neutral reflection.
    a=raw[:,:,0].astype('float32')
    b=P(w)/255.
    roi=(slice(192,371),slice(814,1061))
    pane=v[roi]
    pane*=b[roi]
    pale=smooth((a[roi]-212.)/35.)
    pane[:]=np.maximum(.56*pane+.44*pale*b[roi],.94*pale*b[roi])
    # Restore the thinnest letters with an independent brush estimate.
    u=v*(.84+.16*unit(v*7.))
    # Isolated crossbar of the G and the finest serifs can occupy
    # fewer than 36 pixels. Recover these separate strokes by chroma.
    zone=np.zeros_like(u)
    zone[183:365,165:800]=1.
    zone[204:375,1370:1765]=1.
    neutral=smooth((q0(raw)-180.)/62.)*zone
    a=spread(P(neutral>.33),1)
    candidate=np.maximum(u,neutral*a)
    u=unit(candidate)
    save(M/'stencil.png',u8(u*255.))
    return u
def sample_press():
    return read(M/'stencil.png').astype('float32')*(1./255.)
def remove(art,typebase):
    mask=spread(P(typebase>.084),2)
    zone=np.zeros_like(mask)
    zone[183:365,165:815]=1.;zone[204:375,1370:1765]=1.
    sure=(q0(art)>169.)*zone
    mask=np.maximum(mask,spread(P(sure),2))
    # Sample both sides of a narrow serif. The nearest painted area behind
    # a letter is inferred, including the hair passing below the left O.
    roi=BAND
    gt=art[roi].copy()
    m=mask[roi]
    z=c.inpaint(gt,np.uint8(m*255.),3.2,c.INPAINT_NS)
    h=c.inpaint(gt,np.uint8(m*255.),6.3,c.INPAINT_TELEA)
    hidden=P(z)*.68+P(h)*.32
    a=blur(m,1.13)
    blend=gt*(1.-a[:,:,None])+hidden*a[:,:,None]
    p=art.copy();p[roi]=u8(blend)
    return p
def ref_sheet(ink):
    ids=[5307,5309,5311,5313,5315,5316,5318,5320,5322]
    pics={n:m for n,m in shots(ids)}
    ref=pics[REF]
    gate=1.-spread(P(ink>.03),4)
    gate[:5]=0.;gate[-5:]=0.
    # In the eye area retain all thin lashes. We can treat the paper as
    # continuous on each side of the glass crossing it.
    weight=np.zeros((H,W),np.float32)
    paint=np.zeros((H,W,3),np.float32)
    pulls={}
    r=remove(ref,ink)
    for n,q in pics.items():
        if n==REF:
            p=r.copy();w=np.full((H,W),1.38,np.float32)
        else:
            p=remove(q,ink)
            mesh=heat(5200,p,r,gate)
            pulls[str(n)]=mesh.astype('float16')
            p=bend(p,mesh)
            edge=abs(P(gray(p))-P(gray(r)))
            w=.66/(1.+np.square(edge/11.))
            if n>=5318:w[-4:]=0.
            if n in [5311,5315]:w*=1.74
        weight+=w
        paint+=P(p)*w[:,:,None]
        print(n,'registration weight',round(float(w.mean()),3),flush=True)
    # Very fine, high-confidence ridges of gold need a little local contrast.
    base=paint/np.maximum(.01,weight[:,:,None])
    y=P(gray(u8(base)))
    ridge=np.clip(y-blur(y,1.2),-12.,12.)
    base+=.16*ridge[:,:,None]
    save(M/'portrait.png',u8(base))
    np.savez_compressed(C/'registered.npz',**pulls)
    inkproof=np.vstack([ref[BAND],u8(base[BAND]),u8(np.broadcast_to(ink[BAND][:,:,None],ref[BAND].shape)*255.),u8(base[BAND]+(PRINT-base[BAND])*ink[BAND][:,:,None])])
    save(F/'lifted.jpg',inkproof)
if __name__=='__main__':
    stamp=engraving()
    ref_sheet(stamp)
