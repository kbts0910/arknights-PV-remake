"""Observe the lettering on the vertical gilded panel."""
from gild import *
def source(n,panel,frame,mesh=None):
    a=view(panel,n)
    if mesh is None:
        nodes=heat(n,a,frame)
    else:nodes=mesh[str(n)]
    return bend(a,nodes),nodes
def review():
    panel=read(MATS/'painting.png')
    ns=[5114,5118,5128,5132,5145,5156,5158,5159,5160,5164,5179,5196,5206,5207,5208,5210,5227,5231,5260,5284,5294]
    rows=[]
    for n,q in shots(ns):
        a,nodes=source(n,panel,q)
        diff=P(q)-P(a)
        x=unlettered(n)>0.
        d=np.abs(diff[x]);print(n,'mean',round(float(d.mean()),3),'P98',np.percentile(d,[90,95,98,99.9]).round(1),flush=True)
        loc=np.s_[185:370,288:1642]
        shot=down(q[loc])
        trans=down(u8(diff[loc]+128.))
        tile=np.vstack([shot,trans])
        c.putText(tile,str(n),(4,20),0,.44,(89,205,249),1,c.LINE_AA)
        rows.append(tile)
        if len(rows)==3:
            save(STUDY/f'line_{n}.jpg',np.vstack(rows));rows=[]
        if n in [5114,5132,5158,5180,5231,5294]:
            save(STUDY/f'edge_{n}.jpg',np.vstack([q,a,u8(128.+1.46*diff)]))
if __name__=='__main__':review()
