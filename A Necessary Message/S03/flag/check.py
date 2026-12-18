"""Local full-frame comparisons. Every export is assembled solely from the manifest."""
from board import *
import argparse

def heading(n,w,what):
    h=np.full((31,w,3),(29,28,29),np.uint8)
    c.putText(h,'F'+str(n)+'     '+what,(8,22),c.FONT_HERSHEY_SIMPLEX,.57,(226,227,229),1,c.LINE_AA)
    return h
def summarize(dest,scene,rows):
    # Register the common sky print and the lower lettering independently.
    previous=initial(ROOT/'S03/graves/overlay.json')
    carry={m['file']:m for m in scene.layers if m['name'].startswith('lead_')}
    seam={}
    for previous_print in previous:
        n,x,y,s,a,r=previous_print['keys'][-1]
        first=carry[previous_print['file']]['keys'][0]
        name=previous_print['name']
        delta=[round(first[1]-x,3),round(first[2]-y,3)]
        assert first[0]==1222 and n==1221 and delta==[0,0 if name.startswith('corner') else -1],name
        seam[name]=delta
    assert len(seam)==8
    result={'images':len({m['file'] for m in scene.layers}),'layers':len(scene.layers),
        'frames':len(rows),'carry_displacement_px':seam,'holds':list(HOLDS),'groups':[]}
    a=np.asarray(rows)
    for lo,hi in [(1222,1236),(1237,1288),(1289,1297),(1298,1319),(1320,1325),(1326,1326),(1222,1326)]:
        section=a[(a[:,0]>=lo)&(a[:,0]<=hi)]
        avg=section.mean(0)
        index=np.argmax(section[:,2])
        result['groups'].append({'range':[lo,hi],'mae':round(float(avg[2]),4),
             'G_reference':round(float(avg[7]),3),'G_reconstruction':round(float(avg[8]),3),
             'red_reference_pct':round(float(avg[9]),3),'red_reconstruction_pct':round(float(avg[10]),3),
             'peak_error_frame':int(section[index,0]),'peak_frame_mae':round(float(section[index,2]),4)})
    (dest/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf8')
def test(quick):
    if quick:
        dest=BASE/'study'/'compare'
        if (BASE/'pencil.json').exists():
            parts=['S03/flag/'+l+'.json' for l in ['atmosphere','pencil','type']]
            frames0=sorted(set(k['keys'][0][0] for k in initial(BASE/'pencil.json')))
        else:
            parts=['S03/flag/layers.json']
            frames0=[1222,1227,1231,1239,1248,1258,1268,1278,1288,1293,1299,1305,1314,1318,1323]
    else:
        dest=BASE/'review'
        parts=['S03/flag/layers.json']
        frames0=list(range(START,END+1))
    dest.mkdir(exist_ok=True,parents=True)
    scene=Scene(parts)
    shown={1222,1227,1231,1236,1237,1240,1245,1249,1253,1258,1264,1265,1269,
           1273,1279,1288,1289,1292,1298,1299,1300,1303,1305,1308,1314,1318,1320,1323,1325,1326}
    data=[]
    sheets=[]
    prev=None
    for n,source in grab(frames0,crop=False):
        src=source[132:948]
        rep=scene.render(n)
        assert rep.shape==src.shape and rep.dtype==np.uint8
        visible=[x[0]['name'] for x in scene.byframe[n]]
        if n<1326 and not quick:
            assert sum(x.startswith('shaft_') for x in visible)==1
            assert sum(x.startswith('fly_') for x in visible)==1
            assert sum(x.startswith('lead_corner') for x in visible)==2
        if prev is None:
            step=0.
            refstep=0.
        else:
            step=c.absdiff(rep,prev).mean()
            refstep=c.absdiff(src,psrc).mean()
        if n in HOLDS and not quick:
            assert step<.5,(n,step)
        last=c.absdiff(src,rep)
        if n==1326:
            assert visible==['red_field'],visible
            assert np.max(np.abs(rep.astype(np.float32)-RED))==0
        def red(p):
            score=p[:,:,2].astype(np.float32)-p[:,:,0]
            return float(np.mean(score>=24.)*100)
        def coverage(p):
            return float(np.mean(p[:,:,1]>205)*100)
        row=[n,len(visible),last.mean(),(last>32).mean()*100,
             last[:,:430].mean(),last[:,540:1300].mean(),last[:,1300:].mean(),
             src[:,:,1].mean(),rep[:,:,1].mean(),red(src),red(rep),
             coverage(src),coverage(rep),refstep,step]
        data.append(row)
        if quick or n in shown:
            summary=np.vstack([heading(n,1920,'Reference above / Reconstruction below'),src,rep])
            save(dest/f'F{n}.jpg',summary)
            a=np.hstack([src,rep])
            reduced=c.resize(a,(1728,367),interpolation=c.INTER_AREA)
            sheets.append(np.vstack([heading(n,1728,'Reference left / Reconstruction right'),reduced]))
            if len(sheets)==4:
                save(dest/f'contact_{n}.jpg',np.vstack(sheets))
                sheets.clear()
            if n in [1231,1249,1265,1279,1289,1299,1303,1318]:
                detail=np.hstack((src[116:624,624:1390],rep[116:624,624:1390]))
                save(dest/f'fold_{n}.jpg',np.vstack([heading(n,detail.shape[1],'Fold detail'),detail]))
        prev=rep.copy()
        psrc=src.copy()
        if n%10==0:print(n,round(float(last.mean()),3),flush=True)
    if sheets:save(dest/'contact_last.jpg',np.vstack(sheets))
    names='frame,visible,MAE,pct_over32,left_MAE,centre_MAE,right_MAE,G_ref,G_rep,red_ref,red_rep,white_ref,white_rep,step_ref,step_rep'
    np.savetxt(dest/'check.csv',np.asarray(data),header=names,comments='',fmt='%.5f',delimiter=',')
    if not quick:summarize(dest,scene,data)
    avg=np.mean(data,axis=0).round(4)
    print('Checked',len(data),avg,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true')
    test(parser.parse_args().quick)
