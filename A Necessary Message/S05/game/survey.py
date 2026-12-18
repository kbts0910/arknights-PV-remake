"""Independent inspection of camera geometry. Hammered letterpress is
held out before estimating the displacement of the scene and its pieces.
Tracks and camera solutions are retained as small editable arrays.
"""
from board import *
from trace import white_mask
import csv
OUT=BASE/'camera'
OUT.mkdir(exist_ok=True)
CUTS=(1898,1962,1977,1995,2016,2077,2146)
def views(f,n):
    small=c.resize(f[132:948],(960,408),interpolation=c.INTER_AREA)
    ink=white_mask(small)
    guard=spread(ink.astype(np.uint8),8)
    if n<2016:guard[:,:143]=1;guard[:,812:]=1
    elif n<2077:
        guard[:145]=1
        guard[289:,:154]=1
    else:
        guard[:121,761:]=1
        guard[:,814:886]=1
    guard[:9,:]=1
    guard[-9:,:]=1
    guard[:,:9]=1
    guard[:,-9:]=1
    p=c.cvtColor(small,c.COLOR_BGR2GRAY)
    return p,np.uint8(1-guard)
def clean(p,mask):
    # Suppress only the interfering white type in the sparse flow pass.
    return np.where(mask,p,np.uint8(np.minimum(99,p*.43)))
def rmotion(pts1,pts2):
    M,mask=c.estimateAffinePartial2D(pts1,pts2,method=c.RANSAC,ransacReprojThreshold=3.)
    if M is None:return np.eye(3),0.
    return np.vstack([M,[0.,0.,1.]]),float(mask.mean())
def projection(pts1,pts2,A):
    H,mask=c.findHomography(pts1,pts2,method=c.RANSAC,ransacReprojThreshold=2.25,maxIters=640)
    if H is None:return A,0.
    points=P([[0.,0.],[960.,0.],[960.,408.],[0.,408.],[480.,204.]])
    if np.max(np.abs(warp(H,points)-warp(A,points)))>116:return A,float(mask.mean())
    return H,float(mask.mean())
P=np.float32
def warp(H,points):
    return c.perspectiveTransform(np.float32(points).reshape((-1,1,2)),H)[:,0,:]
def measure(n,old,new):
    a,mask1=old
    b,mask2=new
    # A local contrast response is needed on the shaded pieces.
    ac=c.createCLAHE(clipLimit=2.25,tileGridSize=(12,6))
    ca,cb=ac.apply(a),ac.apply(b)
    pts=c.goodFeaturesToTrack(ca,1200,.0018,6.,blockSize=5,mask=mask1)
    ra,rb=clean(ca,mask1),clean(cb,mask2)
    opt=dict(winSize=(19,19),maxLevel=4,criteria=(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_COUNT,26,.012))
    if pts is None:return np.eye(3),np.eye(3),np.zeros((0,4)),0.,0.
    q,valid,err=c.calcOpticalFlowPyrLK(ra,rb,pts,None,**opt)
    back,valid2,err2=c.calcOpticalFlowPyrLK(rb,ra,q,None,**opt)
    v=((valid>0)&(valid2>0)&(err<28))[:,0]
    v&=np.linalg.norm(pts-back,axis=2)[:,0]<1.8
    x,y=np.rint(q[:,0]).astype('int32').T
    v&=(x>=0)&(x<960)&(y>=0)&(y<408)
    v&=(mask2[np.clip(y,0,407),np.clip(x,0,959)]>0)
    start,end=pts[v,0],q[v,0]
    if len(start)<7:return np.eye(3),np.eye(3),np.zeros((0,4)),0.,0.
    A,r=rmotion(start,end)
    H,s=projection(start,end,A)
    return A,H,np.hstack((start,end)),r,s
def sweep():
    previous=None
    matrices=[]
    tr={}
    rows=[]
    for n,f in grab(range(START,END+1),crop=False):
        now=views(f,n)
        if n in CUTS or n in HOLDS:
            A=H=np.eye(3)
            tracks=np.zeros((0,4))
            mixed=general=1.
        else:A,H,tracks,mixed,general=measure(n,previous,now)
        previous=now
        tr[str(n)]=tracks*2.
        scale=np.diag([2.,2.,1.])
        A=scale@A@np.linalg.inv(scale)
        H=scale@H@np.linalg.inv(scale)
        matrices.append(np.stack([A,H]))
        p=warp(A,[[960.,408.]])[0]-[960.,408.]
        rot=np.arctan2(A[1,0],A[0,0])*180/np.pi
        zoom=np.linalg.norm(A[0,:2])
        rows.append([n,len(tracks),mixed,general,*p,rot,zoom])
        if n%20==0:print(n,len(tracks),*np.round(p,3),round(zoom,3),flush=True)
    np.savez_compressed(OUT/'tracks.npz',**tr)
    np.save(OUT/'projection.npy',np.asarray(matrices))
    np.savetxt(OUT/'summary.csv',np.asarray(rows),delimiter=',',comments='',fmt='%.6f',
              header='to,points,affine_inliers,homography_inliers,centre_dx,centre_dy,roll_clockwise,scale')
if __name__=='__main__':sweep()
