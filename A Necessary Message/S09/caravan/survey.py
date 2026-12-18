"""Measure the three cuts independently of the typography."""
from painter import *
import csv
FRAMES=[3400,3403,3407,3411,3415,3419,3423,3427,3430,3432,3434,3435,
 3436,3439,3443,3448,3452,3456,3460,3464,3469,3474,3479,3484,
 3485,3488,3491,3495,3498,3502,3506,3510,3514,3518,3521,3525,
 3528,3531,3534,3538,3542,3545,3547,3548]
def motion(p,f):
    H,W=f.shape
    seeds=c.goodFeaturesToTrack(p,1850,.0038,7.,blockSize=5)
    if seeds is None:return None
    settings=dict(winSize=(19,19),maxLevel=3,criteria=(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,22,.008))
    nxt,ok,loss=c.calcOpticalFlowPyrLK(p,f,seeds,None,**settings)
    orig,ok2,backloss=c.calcOpticalFlowPyrLK(f,p,nxt,None,**settings)
    valid=((ok>0)&(ok2>0)&(loss<14.)&(backloss<14.))[:,0]
    valid&=np.linalg.norm(seeds-orig,axis=2)[:,0]<1.1
    if valid.sum()<8:return None
    return np.hstack((seeds[valid,0],nxt[valid,0]))*1.6
def fit(matrix,u,v,x,y):
    values=matrix[(matrix[:,0]>=u)&(matrix[:,0]<x)&(matrix[:,1]>=v)&(matrix[:,1]<y)]
    if len(values)<7:return [0]*7
    a,b=values[:,:2].copy(),values[:,2:].copy()
    M,ok=c.estimateAffinePartial2D(a,b,method=c.RANSAC,ransacReprojThreshold=1.74,maxIters=500)
    if M is None:return [0]*7
    center=P([(u+x)/2.,(v+y)/2.])
    velocity=M[:,:2]@center+M[:,2]-center
    shift=np.linalg.norm(b-(a@M[:,:2].T+M[:,2]),axis=1)
    theta=np.arctan2(M[1,0],M[0,0])*180./np.pi
    return [len(a),ok.mean(),*velocity,np.linalg.norm(M[0,:2]),theta,np.median(shift)]
def board_bank(slots,count):
    while len(slots)%3:slots.append(np.zeros_like(slots[0]))
    return np.vstack([np.hstack(slots[k:k+3]) for k in range(0,len(slots),3)])
def measure():
    rows=[]
    pairs={}
    stores=[]
    previous=None
    for n,f in grab(range(START,END+1),crop=False):
        active=f[132:948]
        small=c.resize(active,(1200,510),interpolation=c.INTER_AREA)
        g=c.cvtColor(small,c.COLOR_BGR2GRAY)
        match=motion(previous,g) if previous is not None else None
        delta=0. if previous is None else c.absdiff(g,previous).mean()
        previous=g
        if match is None:match=np.empty((0,4),np.float32)
        pairs[str(n)]=match
        results=[n,delta,g.mean(),g.std(),f[:132, :, 1].mean(),f[948:,:,1].mean()]
        results+=fit(match,0,0,1920,816)
        results+=fit(match,685,8,1322,688)
        results+=fit(match,1350,0,1890,780)
        results+=fit(match,3,0,570,802)
        rows.append(results)
        if n in FRAMES:
            preview=c.resize(f,(458,258),interpolation=c.INTER_AREA)
            c.putText(preview,str(n),(8,23),c.FONT_HERSHEY_SIMPLEX,.54,(211,204,187),1,c.LINE_AA)
            stores.append(preview)
            save(STUDY/'frames'/f'{n}.jpg',f)
        if n%10==0 or 3434<=n<=3438 or 3483<=n<=3487 or delta<.8:print(n,round(float(delta),3),np.round(results[13:20],4).tolist(),flush=True)
    np.savez_compressed(TRACK/'steps.npz',**pairs)
    with (TRACK/'survey.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['f','delta','mean','stdev','upper','lower']+[s+'_'+k for s in ['all','body','right','left']
          for k in ['count','ratio','dx','dy','scale','roll','median']])
        writer.writerows(rows)
    for i in range(0,len(stores),12):
        save(STUDY/('contact_'+str(FRAMES[i])+'.jpg'),board_bank(stores[i:i+12],12))
if __name__=='__main__':measure()
