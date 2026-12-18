"""Validate all projected parts, the edit path and motion of the right
flare. Measurements use the full unencoded picture at the same frame
numbers as Studio.edit, independent from the projection code."""
from extract import *
from Studio.edit import image as conform
from Studio.layers import Scene
REVIEW=BASE/'review'
def scene():
    return Scene([BASE/'layers.json'],origin=0,h=1080)
def census(sc):
    claims={}
    assert sorted(sc.byframe)==list(range(LO,HI+1))
    assert len({o['name'] for o in sc.layers})==len(sc.layers)
    assert len({o['file'] for o in sc.layers})==len(sc.layers)
    size=0
    for o in sc.layers:
        p=ROOT/o['file']
        assert p.is_file() and p.is_relative_to(BASE/'art'),o['file']
        size+=p.stat().st_size
        k=o['part']
        claims[k]=claims.get(k,0)+1
    print('Frames',len(sc.byframe),'layers',len(sc.layers),'MiB',round(size/1024**2,2),'groups',len(claims),flush=True)
    print('Parts',claims,flush=True)
    for n in seq():
        mats=[(BASE/'camera'/k/f'{n}.npz').stat().st_mtime for k in ('lens','projection','etchings','press')]
        if mats!=sorted(mats):print('Calibration timestamps out of order',n)
        if (BASE/'art/Tomo'/f'Tomo_{n}.png').stat().st_mtime<mats[-1]:print('Print has a newer calibration',n)
    for n in (5297,5300,5318,5323,5344,5374):
        assert np.array_equal(sc.render(n),conform(n)),n
    print('Conform 5297 5300 5318 5323 5344 5374 exact',flush=True)
def focus(im):
    roi=im[262:818]
    records=[]
    # Bright-energy centroid in fixed windows, including the natural
    # background inside the window. This does not estimate depth.
    for x,y,r,b in [(1749,44,1919,399),(1450,0,1722,190)]:
        spot=P(roi[y:b,x:r])
        weights=np.maximum(spot[:,:,1]-52.,0.)*np.maximum(spot[:,:,2]-107.,0.)
        xx,yy=coords(b-y,r-x)
        m=weights.sum()
        records.append([x+(xx*weights).sum()/max(m,.001),y+(yy*weights).sum()/max(m,.001),m/1.e6])
    return P(records)
def optical(before,now,anchors):
    a=gray(before[FRAME]);b=gray(now[FRAME])
    v,ok,err=c.calcOpticalFlowPyrLK(a,b,anchors,None,winSize=(25,25),maxLevel=2)
    take=(ok.ravel()>0)&(err.ravel()<21.)
    return v[:,0,:]-anchors[:,0,:],take
def motion(ref0,ref1,art0,art1):
    allowed=np.zeros((H,W),np.uint8)
    allowed[115:261,1001:1197]=1
    allowed[320:526,1172:1424]=1
    allowed[12:213,434:770]=1
    allowed[382:515,820:1056]=1
    points=c.goodFeaturesToTrack(gray(ref0[FRAME]),650,.003,7.,mask=allowed)
    a,good=optical(ref0,ref1,points)
    b,clear=optical(art0,art1,points)
    i=good&clear
    err=np.linalg.norm(a[i]-b[i],axis=1)
    return [i.sum(),np.median(err),np.percentile(err,90)]
def check(sc):
    rows=[]
    ref=art=None
    x=0
    for n,q in grab(range(5300,5375),False):
        current=sc.render(n)
        if ref is not None:
            flow=motion(ref,q,art,current)
            a,b=focus(q),focus(current)
            dis=np.linalg.norm(a[:,:2]-b[:,:2],axis=1)
            row=[n,*flow,*dis,*a[:,2],*b[:,2]]
            rows.append(row)
            if n%10==0 or n>5372:print(n,'tracks/P50/P90/Crescent/Crown',np.round(row[1:6],3),flush=True)
        ref=q;art=current
    stats=np.array(rows)
    np.savetxt(REVIEW/'motion.csv',stats,fmt='%.5f',delimiter=',',header='frame,number_of_tracks,median_motion_error_px,p90_motion_error_px,right_centroid_error_px,upper_centroid_error_px,right_ref_energy,upper_ref_energy,right_remake_energy,upper_remake_energy')
    active=stats[stats[:,0]>=5356]
    print('Median displacement discrepancy',np.median(stats[:,2]),'p90 summary',np.median(stats[:,3]),flush=True)
    print('Bright window centroid errors from F5356',active[:,4:6].mean(0).round(3),flush=True)
def breakdown(sc):
    entries={o['part'] for o in sc.layers}
    lights={'Haze','Chin','Nimbus','Ember','LowerFlame','Band','Crown','Crescent'}
    copy={'Tomo','Rro','Ws','Song'}
    gate={'Upper','Lower'}
    for n in [5344,5374]:
        shapes=[]
        for name,keys in [('Underlying pigment',entries-lights-copy),('Independent optical layers',lights),('Typography',copy),('Result',entries)]:
            model=Scene([dict(layers=[a for a in sc.layers if a['part'] in keys])],origin=0,h=1080)
            im=model.render(n)
            box=small(im,(960,540))
            c.putText(box,name,(18,45),0,.67,(163,196,225),1,c.LINE_AA)
            shapes.append(box)
        save(REVIEW/f'Parts_{n}.jpg',np.vstack([np.hstack(shapes[:2]),np.hstack(shapes[2:])]))
    nextfile=ROOT/'S15/evening/iris/layers.json'
    if nextfile.exists():
        iris=Scene([nextfile],origin=0,h=1080)
        src=dict(grab([5374,5375],False))
        pairs=[]
        for row in ((src[5374],src[5375]),(sc.render(5374),iris.render(5375))):
            pairs.append(np.hstack([small(a,(960,540)) for a in row]))
        save(REVIEW/'Handoff.jpg',np.vstack(pairs))
if __name__=='__main__':
    p=scene()
    census(p)
    breakdown(p)
    if 'quick' not in sys.argv:check(p)
