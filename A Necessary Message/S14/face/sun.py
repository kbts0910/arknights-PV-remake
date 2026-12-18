"""Luminous circles crossing the edit from face to snow. Independent
projection of the six sources from the first black exposure."""
from extract import *
PATH=ROOT/'S15/evening/iris'
LIGHTNAMES=('Nimbus','Ember','LowerFlame','Band','Crown','Crescent')
@lru_cache(1)
def iris():
    entries=json.loads((PATH/'layers.json').read_text(encoding='utf8'))['layers']
    return {o['name'].split('_')[0]:o for o in entries if o['keys'][0][0]==5375 and 3.<=o['z']<=3.61}
@lru_cache(6)
def sprite(k):return read(ROOT/iris()[k]['file'])
def centres():
    parts=[]
    for k in LIGHTNAMES:
        a=sprite(k)
        n,x,y,s,op,r=iris()[k]['keys'][0]
        y-=6.
        bg=np.zeros((H,W,3),np.uint8)
        draw(bg,a,[x,y+6.,s,op,r],origin=262)
        shape=np.maximum(bg[:,:,1],bg[:,:,2])
        i,j=np.indices((H,W))
        w=P(shape)**2
        px=float((w*j).sum()/w.sum())
        py=float((w*i).sum()/w.sum())
        dx=float(np.sqrt(((j-px)**2*w).sum()/w.sum()))
        dy=float(np.sqrt(((i-py)**2*w).sum()/w.sum()))
        print(k,list(a.shape),[float(p) for p in np.percentile(a[:,:,3],[25,95,100])],'at',x,y,np.round([px,py,dx,dy],2),flush=True)
        tile=small(bg[:,950:],(455,261))
        c.putText(tile,k,(6,19),0,.45,(148,199,225),1,c.LINE_AA)
        parts.append(tile)
    save(F/'lights.jpg',np.vstack([np.hstack(parts[i:i+2]) for i in range(0,len(parts),2)]))
def residual():
    ref=read(M/'litho.png')
    a=small(ref,(480,139))
    tiles=[]
    for n,q in shots([5301,5313,5325,*range(5328,5377,2)]):
        m=small(q,(480,139))
        out=u8(P(m)-P(a)+18.)
        if n>=5375:out=m
        c.putText(out,str(n),(2,17),0,.46,(91,188,217),1,c.LINE_AA)
        tiles.append(out)
    tiles.extend([tiles[0]*0]*(-len(tiles)%3))
    save(F/'flare_path.jpg',np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,len(tiles),3)]))
if __name__=='__main__':centres();residual()
