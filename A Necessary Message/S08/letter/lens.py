"""Fit the page and portrait moves directly from static oil-paint points.
Coordinates are in the 1920 by 816 gate.  Saved matrices map a reference
pose (F2900 or F3000) to each screen and permit independent fine adjustment.
"""
from painter import *
import csv
FEATURES={
 'paper':(695,62,1327,570),'left_hand':(799,328,965,529),
 'right_hand':(1150,155,1391,382),'arm':(1267,108,1588,645),
 'waist':(926,550,1463,805),'left_cloth':(691,11,925,217),
 'mullion':(319,0,618,337),'right':(1554,9,1900,794)}
PORTRAIT={
 'face':(873,191,1118,451),'eyes':(883,227,1093,327),
 'bangs':(851,36,1121,249),'left_hair':(675,78,881,535),
 'right_hair':(1088,17,1321,514),'tress':(987,420,1162,611),
 'paper':(881,594,1179,800),'chest':(918,473,1394,786),
 'right':(1315,10,1910,797),'lantern':(211,282,542,495)}
FIELDS=['x','y','scale','angle','stdev','inliers','count']
def regions(shot):return FEATURES if shot==0 else PORTRAIT
def phase(n):return 0 if n<=2958 else 1
def anchor(n):return 2900 if phase(n)==0 else 3000
def spacing(n):
    return ((n-anchor(n))*.965)
def grey(f):
    mono=c.cvtColor(f[132:948],c.COLOR_BGR2GRAY)
    return mono
def allowed(n):
    keep=np.ones((816,1920),np.uint8)
    if n<=2958:
        keep[327:,:925]=0
        keep[327:586,789:920]=1
    else:
        keep[:,:693]=0
        keep[538:,:1109]=0
    keep[:17]=keep[-17:]=0
    return keep
def track(p,g,seeds,n):
    # The initial estimate permits long baselines without cumulative drift.
    d=spacing(n)
    scale=1. if n<=2958 else 1.-d*.00042
    guess=(seeds-P([960,408]))*scale+P([960,408])
    guess[:,:,1]+=d*(1.119 if n<=2958 else .621)
    opt=dict(winSize=(22,22),maxLevel=2,criteria=(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,24,.013))
    q,ok,score=c.calcOpticalFlowPyrLK(p,g,seeds,P(guess),flags=c.OPTFLOW_USE_INITIAL_FLOW,**opt)
    res,ok2,reverse=c.calcOpticalFlowPyrLK(g,p,q,seeds.copy(),flags=c.OPTFLOW_USE_INITIAL_FLOW,**opt)
    valid=((ok>0)&(score<20.)&(ok2>0)&(reverse<19.2))[:,0]
    valid&=np.linalg.norm(seeds-res,axis=2)[:,0]<1.18
    valid&=(q[:,0,1]>3.)&(q[:,0,1]<812.)
    return seeds[valid,0],q[valid,0]
def field_stats(a,b,area,default):
    x,y,u,v=area
    sub=(a[:,0]>=x)&(a[:,0]<u)&(a[:,1]>=y)&(a[:,1]<v)
    p,q=a[sub].copy(),b[sub].copy()
    if len(p)<5:return default,None,None
    M,ok=c.estimateAffinePartial2D(p,q,method=c.RANSAC,ransacReprojThreshold=1.32,maxIters=210,confidence=.99)
    if M is None:return default,None,None
    M=np.vstack((M,[0.,0.,1.]))
    ctr=P([(x+u)/2.,(y+v)/2.])
    vel=points(M,ctr)-ctr
    residual=np.linalg.norm(points(M,p)-q,axis=1)
    a=np.degrees(np.arctan2(M[0,1],M[0,0]))
    s=np.linalg.norm(M[0,:2])
    return M,[*vel,s,a,np.median(residual),ok.mean(),len(p)],float(ok.mean())
def measure():
    counts={}
    obs={}
    guides=frames([2900,3000])
    for shot,(begin,end) in enumerate([(2876,2958),(2959,3061)]):
        fixed=grey(guides[anchor(begin)])
        selection=allowed(begin)
        pts=c.goodFeaturesToTrack(fixed,2340,.00155,6.3,mask=selection,blockSize=5)
        rows=[]
        transforms=[]
        for n,f in grab(range(begin,end+1),crop=False):
            a,b=track(fixed,grey(f),pts,n)
            row=[n]
            base=None
            current=[]
            for kind,box in dict(global_move=(0,0,1920,816),**regions(shot)).items():
                M,info,ratio=field_stats(a,b,box,base)
                if base is None:base=M
                current.append(M)
                row.extend(info if info is not None else [float('nan')]*len(FIELDS))
            rows.append(row)
            transforms.append(current)
            if n%12==0:print('frame',n,np.round(row[1:8],4).tolist(),flush=True)
        np.save(TRACK/f'transforms_{shot}.npy',np.asarray(transforms,np.float64))
        with (TRACK/f'motion_{shot}.csv').open('w',newline='') as file:
            writer=csv.writer(file)
            writer.writerow(['n']+[s+'_'+tag for s in ['global_move',*regions(shot)] for tag in FIELDS])
            writer.writerows(rows)
if __name__=='__main__':measure()
