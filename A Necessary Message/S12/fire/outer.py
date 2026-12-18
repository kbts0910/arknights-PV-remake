"""Find alternative local brushwork for areas concealed by KINGDOMS.
The linked shots of the same plate provide a few unobstructed swatches
of stone, the raised pale cuff and the upper edge of the blade.
"""
from landscape import *
from motion import link
from landmarks import describe,match
from survey import similarity
DONORS=[4328,4331,4338,4357,4369,4379,4388,4404,4410,4423,4427,
        4430,4445,4455,4462,4478,4492,4505,4510,4515,4517,4519]
def primaries():
    pic=read(material('field_samples'))
    visible=read(material('field_known'))
    q=c.resize(pic,(2391,1361),interpolation=c.INTER_AREA)
    mask=shrink(c.resize(visible,(2391,1361)),20)
    sift=c.SIFT_create(nfeatures=5400,contrastThreshold=.018,edgeThreshold=14)
    mono=c.createCLAHE(clipLimit=1.3,tileGridSize=(12,7)).apply(c.cvtColor(q,c.COLOR_BGR2GRAY))
    kp,desc=sift.detectAndCompute(mono,mask)
    mat0=tr(2391./SIZE[0],0.,0.)@WORLD
    loc=points(np.linalg.inv(mat0),P([i.pt for i in kp]))
    desc=np.sqrt(desc/np.maximum(1.,desc.sum(1,keepdims=True)))
    return loc,P(desc)
def solve():
    bank=primaries()
    rows=[]
    for n,f in grab(DONORS,crop=False):
        target=describe(n,f)
        table=match(bank,target,.78)
        M,count,err=similarity(table,4.5)
        if count<5 or not .26<M[0,0]<4.7:
            print('poor',n,count,flush=True)
            continue
        W=link(table,M,True,6.)
        W=link(table,W,True,3.)
        residual=np.linalg.norm(points(W,table[:,:2])-table[:,2:],axis=1)
        k=residual<3.4
        if k.sum()<7:continue
        error=np.median(residual[k])
        print(n,k.sum(),round(float(error),3),np.round(values(W),4).tolist(),
           np.rint(world_box(W)).astype(int).tolist(),flush=True)
        rows.append([n,*values(W),k.sum(),error])
    np.savetxt(TRACK/'outer.csv',D(rows),delimiter=',',fmt='%.8f',header='frame,scale,x,y,count,error')
if __name__=='__main__':solve()
